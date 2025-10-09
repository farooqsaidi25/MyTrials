from playwright.sync_api import sync_playwright, expect

def run_verification(playwright):
    """
    Navigates through the Streamlit app, taking screenshots of each page.
    """
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()

    try:
        # 1. Navigate to the Dashboard (main page)
        page.goto("http://localhost:8501", timeout=60000)
        # Wait for the main title to be visible to ensure the page has loaded
        expect(page.get_by_role("heading", name="Dashboard")).to_be_visible()
        page.screenshot(path="jules-scratch/verification/01_dashboard.png")
        print("Screenshot of Dashboard page taken.")

        # 2. Navigate to the Inventory page
        page.get_by_role("link", name="Inventory").click()
        expect(page.get_by_role("heading", name="Inventory Management")).to_be_visible()
        page.screenshot(path="jules-scratch/verification/02_inventory.png")
        print("Screenshot of Inventory page taken.")

        # 3. Navigate to the Sales page
        page.get_by_role("link", name="Sales").click()
        expect(page.get_by_role("heading", name="Sales Tracking")).to_be_visible()
        page.screenshot(path="jules-scratch/verification/03_sales.png")
        print("Screenshot of Sales page taken.")

        # 4. Navigate to the Reports page
        page.get_by_role("link", name="Reports").click()
        expect(page.get_by_role("heading", name="Reports")).to_be_visible()
        page.screenshot(path="jules-scratch/verification/04_reports.png")
        print("Screenshot of Reports page taken.")

    except Exception as e:
        print(f"An error occurred: {e}")
        page.screenshot(path="jules-scratch/verification/error.png")

    finally:
        # Clean up
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run_verification(playwright)