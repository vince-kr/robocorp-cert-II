import os
import time

from robocorp import browser
from robocorp.tasks import task
from RPA.Archive import Archive
from RPA.HTTP import HTTP
from RPA.PDF import PDF
from RPA.Tables import Tables

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    download_orders_file()
    orders = create_orders_table()

    browser.configure(slowmo=120)
    open_robot_order_website()
    for order in orders:
        close_annoying_modal()
        fill_the_form(order)
        order_number = submit_order()
        screenshot_path = take_screenshot(order_number)
        pdf_path = create_pdf(order_number)
        embed_screenshot_to_receipt(screenshot_path, pdf_path)
        subsequent_order()
    archive_receipts()


def download_orders_file():
    """Download up to date orders"""
    http = HTTP()
    http.download("https://robotsparebinindustries.com/orders.csv",
                  target_file="source-files/orders.csv",
                  overwrite=True
                  )

def create_orders_table():
    """Create a table from downloaded CSV orders"""
    return Tables().read_table_from_csv("source-files/orders.csv")

def open_robot_order_website():
    """Open the order platform"""
    browser.goto(url="https://robotsparebinindustries.com/#/robot-order")

def close_annoying_modal():
    """Give up all of your constitutional rights"""
    browser.page().click("text=OK")

def fill_the_form(order):
    """Enter details of one order and submit"""
    page = browser.page()
    page.select_option("#head", str(order["Head"]))
    body_option_selector = "#id-body-" + str(order["Body"])
    page.check(body_option_selector)
    legs_selector = "[type=number]"
    page.fill(legs_selector, str(order["Legs"]))
    page.fill("#address", order["Address"])
    page.click("#preview")

def submit_order():
    """Attempt to submit until any server errors are gone"""
    page = browser.page()
    order_button = page.locator("#order")
    while order_button.count() > 0:
        page.click("#order")
        time.sleep(0.5)
    order_number = page.locator("css=p", has_text=r"RSB-ROBO-ORDER")
    return order_number.inner_text()

def take_screenshot(order_number):
    """Screenshot image of the robot to be shipped"""
    screenshot_path = f"output/screenshots/{order_number}.png"
    browser.page().screenshot(path=screenshot_path)
    return screenshot_path

def create_pdf(order_number):
    """Create a PDF file based on the order number"""
    receipt_html = browser.page().locator("#receipt").inner_html()
    pdf_path = f"output/receipts/{order_number}.pdf"
    PDF().html_to_pdf(receipt_html, pdf_path)
    return pdf_path

def embed_screenshot_to_receipt(screenshot_path, pdf_path):
    """Add screenshot to PDF receipt"""
    PDF().add_files_to_pdf([screenshot_path,], pdf_path, append=True)

def subsequent_order():
    """Return to the order form after submitting a successful order"""
    browser.page().click("#order-another")

def archive_receipts():
    """Create zip archive from PDF receipts"""
    Archive().archive_folder_with_zip("output/receipts", "output/receipts.zip")