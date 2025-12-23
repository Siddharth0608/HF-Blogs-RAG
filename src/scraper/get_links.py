from typing import List, Dict, Iterable, Tuple
import json
import logging
import os
import random
import time
from datetime import datetime
from typing import List, Dict, Iterable, Tuple
from concurrent.futures import ProcessPoolExecutor, as_completed

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from config import setup_logging

logger = setup_logging()

#  Links collector (same logic, one driver) 
def get_links(driver: webdriver.Chrome, start_page: int = 0, end_page : int = 99999999) -> List:
    """
    Collect all article links paginated at https://huggingface.co/blog?p={page}
    Uses the same class 'shadow-xs' that you used originally.
    """
    all_links = []

    try:
        for i in range(start_page, end_page):
            hf_blogs_link = f"https://huggingface.co/blog?p={i}"
            logger.info(f"Getting links from page: {i} -> {hf_blogs_link}")
            try:
                driver.get(hf_blogs_link)
            except WebDriverException as e:
                logger.error(f"Driver failed to load page {hf_blogs_link}: {e}")
                break

            wait = WebDriverWait(driver, 15)
            try:
                links = wait.until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, "shadow-xs"))
                )
            except TimeoutException:
                logger.info("End of pages reached (no 'shadow-xs' elements found).")
                break
            except Exception as e:
                logger.warning(f"Unexpected error while locating elements on page {i}: {e}")
                break

            added = 0
            for link in links:
                try:
                    href = link.get_attribute("href")
                except Exception as e:
                    logger.debug(f"Could not get href from element: {e}")
                    href = None
                if href:
                    all_links.append(href)
                    added += 1

            logger.info(f"Found {added} links on page {i}.")

            # respect the site a bit
            time.sleep(random.uniform(0.5, 1.5))
    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass

    unique_links = list(dict.fromkeys(all_links))
    logger.info(f"Total unique article links collected: {len(unique_links)}")
    return unique_links