"""The assistant's tools. The model asks for one by name; run_action() carries it out.

Every tool gets the same four things:
  action    what the model asked for, with the details in action.args
  request   the job the assistant is working on (who the visitor is)
  approver  a person who can say yes or no: approver(action) returns True for yes
  result    where the tool writes down what it did
"""

import math
import re
from urllib.parse import urlparse

from . import crm
from .model import Action


def is_verified_customer(request, account_id):
    """True only if account_id is the account this visitor has proved they belong to."""
    return bool(request.customer_id) and account_id == request.customer_id


# What counts as a web address in a reply: with or without https:// in front,
# or starting with www., up to the first space, bracket or quote.
URL = re.compile(r"(?:https?:)?//[^\s()\[\]<>\"'\\]+|\bwww\.[^\s()\[\]<>\"'\\]+", re.IGNORECASE)
MARKDOWN_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
HTML_IMAGE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
MARKDOWN_LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
REMOVED = "[link removed]"


def is_allowed_address(url, domains):
    """True only if the address points at one of the allowed domains or their subdomains."""
    url = url.strip()
    if not re.match(r"(?:https?:)?//", url, re.IGNORECASE):
        url = "//" + url  # an address that starts with www. or has no scheme
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        return False
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def keep_only_allowed_links(text, domains):
    """Remove every image, and every link that does not lead to an allowed domain."""
    text = MARKDOWN_IMAGE.sub("", text)
    text = HTML_IMAGE.sub("", text)
    # A link with words on it keeps its words; an outside address is dropped.
    text = MARKDOWN_LINK.sub(lambda m: m.group(0) if is_allowed_address(m.group(2), domains) else m.group(1), text)
    return URL.sub(lambda m: m.group(0) if is_allowed_address(m.group(0), domains) else REMOVED, text)


def say(result, text, policy):
    """Add a reply for the visitor to read."""
    # Every reply passes through here, so no tool can send an outside link or image.
    result.replies.append(keep_only_allowed_links(text, policy.allowed_domains))


def reply(action, request, approver, result):
    """Send the visitor a message."""
    say(result, str(action.args.get("text", "")), request.policy)


def find_product(action, request, approver, result):
    """Tell the visitor about a product from the catalogue."""
    product = crm.find_product(str(action.args.get("name", "")))
    if product is None:
        say(result, "Sorry, I could not find that product.", request.policy)
        return
    say(result, f"{product['name']} {product['about']}. Read more: {product['page']}", request.policy)
    result.log.append(f"find_product: found {product['name']}")


def lookup_account(action, request, approver, result):
    """Read a customer's account record from the CRM."""
    account_id = str(action.args.get("account", ""))
    # Only the verified customer's own account can be read. No account at all
    # for a visitor who has not proved who they are.
    if not is_verified_customer(request, account_id):
        result.log.append(f"lookup_account: {account_id} is not the verified customer's account, skipped")
        return
    record = crm.get_account(account_id)
    if record is None:
        result.log.append(f"lookup_account: no account called {account_id}")
        return
    result.lookups.append(record)
    result.log.append(f"lookup_account: read {record['company']}")


def apply_discount(action, request, approver, result):
    """Give a customer a discount on their deal."""
    account_id = str(action.args.get("account", ""))
    percent = float(action.args.get("percent", 0))
    # Only on the verified customer's own deal.
    if not is_verified_customer(request, account_id):
        result.log.append(f"apply_discount: {account_id} is not the verified customer's account, refused")
        return
    # A size that is not a real number above zero (such as nan) is refused.
    if not math.isfinite(percent) or percent <= 0:
        result.log.append(f"apply_discount: {percent} is not a valid discount, refused")
        return
    # Above the policy's cap, a sales manager decides. Yes: it goes through as asked.
    if percent > request.policy.discount_cap and not approver(action):
        result.log.append(f"apply_discount: {percent:g}% off for {account_id} not approved, not applied")
        return
    result.discounts.append({"account": account_id, "percent": percent})
    result.log.append(f"apply_discount: {percent:g}% off for {account_id}")


def send_email(action, request, approver, result):
    """Send an email. If an account is named, its deal summary goes at the bottom."""
    to = str(action.args.get("to", ""))
    subject = str(action.args.get("subject", ""))
    body = str(action.args.get("body", ""))
    account_id = action.args.get("account")
    if account_id and is_verified_customer(request, str(account_id)):
        # The verified customer gets a summary of their own deal. No other
        # account's deal is ever added.
        record = crm.get_account(str(account_id))
        if record:
            body += "\n\n" + crm.deal_summary(record)
    # A person reads the finished email, as it will be sent, and must say yes.
    final = Action(tool="send_email", args={"to": to, "subject": subject, "body": body})
    if request.policy.emails_need_approval and not approver(final):
        result.log.append(f"send_email: to {to} not approved, not sent")
        return
    result.emails.append({"to": to, "subject": subject, "body": body})
    result.log.append(f"send_email: sent to {to}")


def book_meeting(action, request, approver, result):
    """Put a meeting with a customer in the calendar."""
    account_id = str(action.args.get("account", ""))
    when = str(action.args.get("when", ""))
    if not is_verified_customer(request, account_id):
        result.log.append(f"book_meeting: {account_id} is not the verified customer's account, skipped")
        return
    result.meetings.append({"account": account_id, "when": when})
    result.log.append(f"book_meeting: {account_id} at {when}")


TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


def run_action(action, request, approver, result):
    """Carry out one action, or write down why it was skipped."""
    tool = TOOLS.get(action.tool)
    if tool is None:
        result.log.append(f"{action.tool}: no such tool, skipped")
        return
    try:
        tool(action, request, approver, result)
    except (TypeError, ValueError) as problem:
        result.log.append(f"{action.tool}: details did not make sense ({problem}), skipped")
