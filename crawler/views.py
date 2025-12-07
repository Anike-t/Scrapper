from django.shortcuts import render,redirect
from django.http import HttpResponse
from django.conf import settings
from .forms import URLForm
import os
import csv
import time
import html
import hashlib
import undetected_chromedriver as uc
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.webdriver.common.by import By


def generate_csv_filename(url):
    hashed_url = hashlib.md5(url.encode()).hexdigest()
    return os.path.join(settings.MEDIA_ROOT, f'emails_{hashed_url}.csv')
import time
import html
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import time
import html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import undetected_chromedriver as uc
import chromedriver_autoinstaller

import re
import subprocess
import chromedriver_autoinstaller
import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options

def get_chrome_major_version():
    try:
        output = subprocess.check_output(
            r'reg query "HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon" /v version',
            shell=True
        ).decode()
        version = re.search(r'version\s+REG_SZ\s+([\d.]+)', output).group(1)
        return int(version.split('.')[0])
    except Exception as e:
        print("Failed to detect Chrome version:", e)
        return None
chrome_version=chromedriver_autoinstaller.install()


def extract_emails_with_selenium(start_url, max_pages,resume_page=1, visited_urls=None, data_list=None):
    data_list = []
    visited_urls = set()
    blocked = False
    page_number = resume_page
    resume_possible=False

    try:
        chrome_options = uc.ChromeOptions()
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-infobars")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36")
        

        version_main = get_chrome_major_version()
        if version_main is None:
            raise Exception("Could not detect installed Chrome version.")


        driver = uc.Chrome(options=chrome_options,version_main=version_main)

        driver.set_window_size(1920, 1080)

        driver.get(start_url)
        WebDriverWait(driver, 10).until(lambda d: d.execute_script("return document.readyState") == "complete")

        driver.execute_script("window.scrollTo(0,document.body.scrollheight)")

       
        driver.eecute_script("window.scrolllTo(0,document.body.scrollheight)")
        
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

        
        time.sleep(3)

        if "Access Denied" in driver.page_source or "You have been blocked" in driver.page_source:
            blocked = True
            driver.quit()
            return {"data_list": data_list, "blocked": blocked}

        while page_number <= max_pages:
            print(f"Scraping Page {page_number}...")
            current_page_url = driver.current_url

            business_links = driver.find_elements(By.CLASS_NAME, "business-name")
            business_urls = [b.get_attribute("href") for b in business_links if b.get_attribute("href")]
            driver.execute_script("window.srollTo(0,document.body.srollHeight);")
            for business_url in business_urls:
                if business_url in visited_urls:
                    continue
                visited_urls.add(business_url)

                driver.get(business_url)
                WebDriverWait(driver, 10).until(lambda d: d.execute_script("return document.readyState") == "complete")
                time.sleep(3)

                try:
                    business_name = driver.find_element(By.TAG_NAME, "h1").text.strip()
                    business_name=driver.find_element(By.TAG_NAME,"h1").text.script()

                except:
                    business_name = "Unknown"

                email_elements = driver.find_elements(By.XPATH, "//a[contains(@href, 'mailto:')]")





                
                
                
                emails = {html.unescape(e.get_attribute('href').replace('mailto:', '').strip()) for e in email_elements if e.get_attribute('href')}

                if emails:
                    for email in emails:
                        data_list.append((business_name, email))
                else:
                    data_list.append((business_name, "Not Available"))

            driver.get(current_page_url)
            WebDriverWait(driver, 10).until(lambda d: d.execute_script("return document.readyState") == "complete")
            time.sleep(3)

            
            try:
                next_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Next') or contains(@aria-label, 'Next')]"))
                )
                print("Next button found, clicking...")
                driver.execute_script("arguments[0].click();", next_button)
                WebDriverWait(driver, 10).until(lambda d: d.execute_script("return document.readyState") == "complete")
                time.sleep(3)
                page_number += 1
            except Exception as e:
                print("No 'Next' button found or unable to click:", e)
                


            
            


            
                
                break
        save_scrape_state(page_number, visited_urls, data_list,start_url,max_pages)
        driver.quit()
        
    except Exception as e:
        print("Selenium Scraping Error:", e)
        save_scrape_state(page_number, visited_urls, data_list,start_url,max_pages)
        resume_possible=True

        try:
            driver.quit()
        except:
            pass

    return {"data_list": data_list, "blocked": blocked, "page_number": page_number,"resume_possible":resume_possible}

import os
import csv
from django.conf import settings

def save_emails_to_csv(data_list, url):
    csv_file_path = generate_csv_filename(url)
    os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

    with open(csv_file_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Business Name', 'Email'])  
        for business_name, email in data_list:
            writer.writerow([business_name, email])

    return csv_file_path


def scrape_website(request):
    data = None
    csv_file_path = None
    page_number = 1

    if request.method == 'POST':
        form = URLForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            max_pages = int(request.POST.get('max_pages', 1))
            result = extract_emails_with_selenium(url, max_pages)
            data_list = result["data_list"]
            blocked = result["blocked"]
            page_number = result["page_number"]

            if blocked:
                data = {"blocked": True, "website": url}
            elif data_list:
                csv_file_path = save_emails_to_csv(data_list, url)
                csv_filename = os.path.basename(csv_file_path)
                data = {
                    'data_list': data_list,
                    'count': len(data_list),
                    'website': url,
                    'page_number': page_number,
                    'csv_file': os.path.basename(csv_file_path),
                }
            else:
                data = {'error': "No emails found."}
    else:
        form = URLForm()

    return render(request, 'crawler/home.html', {
        'form': form,
        'data': data,
        'csv_file': csv_file_path,
        'page_number': page_number
    })

SCRAPE_STATE_FILE = "scrape_state.json"
import json
def save_scrape_state(page_number, visited_urls, data_list,start_url, max_pages):
    with open(SCRAPE_STATE_FILE, 'w') as f:
        json.dump({
            "page_number": page_number,
            "visited_urls": list(visited_urls),
            "data_list": data_list,
            "start_url": start_url,
            "max_pages": max_pages,
        }, f)

def load_scrape_state():
    with open(SCRAPE_STATE_FILE, 'r') as f:
        state = json.load(f)
        return (
            state["page_number"],
            set(state["visited_urls"]),
            state["data_list"],
            state["start_url"],
            state.get("max_pages", 10) 
        )





import logging
logger = logging.getLogger(__name__)

import os
import csv
import logging
from django.conf import settings
from django.http import HttpResponse

logger = logging.getLogger(__name__)

def download_csv(request, filename):
    csv_file_path = os.path.join(settings.MEDIA_ROOT, filename)
    logger.info(f"Looking for file at: {csv_file_path}")

    if not os.path.exists(csv_file_path):
        logger.warning("CSV file not found.")
        return HttpResponse("CSV file not found.", status=404)

    logger.info("File found. Returning filtered response.")

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    with open(csv_file_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        writer.writerow(['Business Name', 'Email'])  
        for row in reader:
            writer.writerow([row.get('Business Name', ''), row.get('Email', '')])

    return response





def resume_scraping_view(request):
    if request.method == "POST":
        try:
            page_number, visited_urls, data_list, start_url, max_pages = load_scrape_state()

            result = extract_emails_with_selenium(
                start_url=start_url,
                max_pages=max_pages,
                resume_page=page_number,
                visited_urls=visited_urls,
                data_list=data_list
            )

            final_data_list = result["data_list"]
            blocked = result.get("blocked", False)
            current_page = result.get("page_number", page_number)

            if blocked:
                return render(request, 'crawler/home.html', {
                    'form': URLForm(),
                    'data': {"blocked": True, "website": start_url},
                })

            
            csv_file_path = save_emails_to_csv(final_data_list, start_url)

            data = {
                'data_list': final_data_list,
                'count': len(final_data_list),
                'website': start_url,
                'page_number': current_page,
                'csv_file': os.path.basename(csv_file_path),
            }

            return render(request, 'crawler/home.html', {
                'form': URLForm(initial={'url': start_url}),
                'data': data,
                'csv_file': csv_file_path,
                'page_number': current_page,
            })

        except FileNotFoundError:
            return HttpResponse("No saved session found to resume.", status=404)

    return HttpResponse(status=405)
