from bs4 import BeautifulSoup
from .utils import clean_text

def parse_shop_card(card_html: str) -> dict:
    """I extract data from the cards on the page."""
    soup = BeautifulSoup(card_html, "html.parser")
    data = {}

    # Shop name
    name_tag = soup.find(["h2", "h3"])
    data["shop_name"] = clean_text(name_tag.get_text()) if name_tag else ""

    # Location
    location_tag = soup.find("p", class_="text-gray-600")
    data["location"] = clean_text(location_tag.get_text()) if location_tag else ""

    # Safe find for phone and email
    phone_tag = soup.find(string=lambda x: x and "Phone:" in x)
    email_tag = soup.find(string=lambda x: x and "Email:" in x)

    # Extract phone
    if phone_tag:
        phone_parent = phone_tag.find_parent("p")
        data["phone"] = clean_text(phone_parent.get_text().replace("Phone:", "")) if phone_parent else ""
    else:
        data["phone"] = ""

    # Extract email
    if email_tag:
        email_parent = email_tag.find_parent("p")
        data["email"] = clean_text(email_parent.get_text().replace("Email:", "")) if email_parent else ""
    else:
        data["email"] = ""

    # View Shop link (safe check)
    view_link = soup.find("a", string=lambda x: x and "View Shop" in x)
    data["detail_url"] = view_link["href"] if view_link and view_link.has_attr("href") else None

    return data


def parse_detail_page(html: str) -> dict:
    """Extracts address, website and other information from the detail page."""
    soup = BeautifulSoup(html, "html.parser")
    data = {}

    def get_field(label):
        # Safe search for p or strong
        p = soup.find("p", string=lambda x: x and label in x)
        if not p:
            strong = soup.find("strong", string=lambda x: x and label in x)
            if strong:
                parent_p = strong.find_parent("p")
                if parent_p:
                    return clean_text(parent_p.get_text().replace(label, ""))
        return clean_text(p.get_text().replace(label, "")) if p else ""

    data["address"] = get_field("Address:")
    data["phone"] = get_field("Phone:")
    data["email"] = get_field("Email:")
    data["website"] = get_field("Website:")
    data["owner"] = ""  # not available on site

    return data
