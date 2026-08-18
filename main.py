import os
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from urllib.parse import urlparse
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")
url = urlparse(DATABASE_URL)

DB_CONFIG = {
    "dbname": url.path[1:],
    "user": url.username,
    "password": url.password,
    "host": url.hostname,
    "port": url.port
}

def log_to_db(scenario_name: str, status: str, details: str):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO automation_logs (scenario_name, status, details) VALUES (%s, %s, %s)",
            (scenario_name, status, details)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Database logging error: {e}")

@app.post("/api/run-otm-login")
def run_otm_login():
    scenario_name = "OTM Login and Navigate to Order Release"
    
    otm_url = os.getenv("OTM_URL")
    username = os.getenv("OTM_USERNAME")
    password = os.getenv("OTM_PASSWORD")
    
    if not all([otm_url, username, password, DATABASE_URL]):
        raise HTTPException(status_code=500, detail="Configuration values are missing in environment variables.")

    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        driver.get(otm_url)
        wait = WebDriverWait(driver, 30)
        
        # 1. Login Phase
        username_field = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='username'], input[name='user'], input#username, input[id*='user']"))
        )
        password_field = driver.find_element(By.CSS_SELECTOR, "input[name='password'], input[name='passwordField'], input#password, input[id*='pass']")
        
        username_field.clear()
        username_field.send_keys(username)
        password_field.clear()
        password_field.send_keys(password)
        time.sleep(1)
        password_field.send_keys(Keys.RETURN)
        
        # 2. Wait for OTM dashboard to render fully
        print("Waiting for OTM dashboard to load...")
        time.sleep(8) 
        
        # 3. Flexible click for 'Booking Operations' card icon using normalize-space
        booking_ops_icon = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//*[normalize-space(text())='Booking Operations' or @title='Booking Operations']"))
        )
        driver.execute_script("arguments[0].scrollIntoView(true);", booking_ops_icon)
        try:
            booking_ops_icon.click()
        except Exception:
            # Fallback to JavaScript click if element overlay blocks standard click
            driver.execute_script("arguments[0].click();", booking_ops_icon)
        
        # 4. Click 'Order Management' using the Oracle JET tree view text class
        order_mgmt_menu = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//span[contains(@class, 'oj-treeview-item-text') and normalize-space(text())='Order Management']"))
        )
        order_mgmt_menu.click()
        
        # 5. Click on 'Order Release' from the expanded tree view
        order_release_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//span[contains(@class, 'oj-treeview-item-text') and normalize-space(text())='Order Release']"))
        )
        order_release_link.click()
        
        time.sleep(5)
        
        driver.quit()
        log_to_db(scenario_name, "SUCCESS", "Successfully logged into OTM and opened Order Release via Booking Operations menu tree.")
        return {"status": "success", "message": "OTM Order Release navigation executed successfully!"}

    except Exception as e:
        driver.quit()
        error_msg = str(e)
        print("----------------- DETAILED ERROR -----------------")
        import traceback
        traceback.print_exc()
        print("--------------------------------------------------")
        log_to_db(scenario_name, "FAILED", error_msg)
        raise HTTPException(status_code=500, detail=error_msg)