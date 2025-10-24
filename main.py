from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
import requests

import asyncio
import aiohttp
from time import time

import os



async def init_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    options.set_preference("browser.cache.disk.enable", False)
    options.set_preference("browser.cache.memory.enable", False)
    options.set_preference("browser.cache.offline.enable", False)
    options.set_preference("network.http.use-cache", False)
    
    driver = webdriver.Firefox(options=options)

    url = "https://2ch.org/a/"
    url = input("send 2ch url to download media from its page (default https://2ch.org/a/)\n")
    driver.get(url)

    wish = int(input("how many media from 2ch whould you download?\n"))

    return driver, wish

async def get_elements(driver, wish):
    all_media = ""

    while len(all_media) < wish:
        all_media = driver.find_elements(By.CLASS_NAME, "post__image-link")
        driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END)

    all_media = all_media[:wish]

    # n = 0
    # for media in all_media:
    #     print(n, media.get_attribute("href"))
    #     print(media.get_attribute("outerHTML"))
    #     n += 1

    return all_media 


async def sort_by_type(all_media):
    videos, images= [], []

    for media in all_media:
        link = str(media.get_attribute("href"))
        if link.split(".")[-1] in ["webm", "mp4", "mov", "avi"]:
            videos.append(media)
        else:
            images.append(media)

    print(f"images: {len(images)}\nvideos: {len(videos)}\n")
    return images, videos


counter = 0
def write_image(data, name):
    global counter
    counter += 1
    filename = f"file-{counter}--{name}"
    with open(f"./saved/{filename}", "wb") as file:
        file.write(data)
        print(filename, "was downloaded")

async def fetch_content(url, session):
    async with session.get(url.get_attribute("href"), allow_redirects=True) as response:
        data = await response.read()

        name = str(url.get_attribute("href")).split("/")[-1]
        write_image(data, name)

async def download_media(images, videos):
    download_type = input("download only images: -I\ndownlaod only videos: -V\ndownload both: -A\n")[1]

    if download_type == "I": links = images
    elif download_type == "V": links = videos
    elif download_type == "A": links = images + videos
    else: await download_media(images, videos)

    tasks = []

    async with aiohttp.ClientSession() as session:
        for url in links:
            task = asyncio.create_task(fetch_content(url, session))
            tasks.append(task)


        await asyncio.gather(*tasks)    
    


async def main():
    try:
        driver, wish = await init_driver()
        all_media = await get_elements(driver, wish)
        images, videos = await sort_by_type(all_media)

        if not os.path.exists("saved"):
            os.makedirs("saved")

        await download_media(images, videos)
    except Exception as e:
        print(f"Error {e}")
    finally:
        if 'driver' in locals():
            driver.quit()
            print("end")




if __name__ == "__main__":
    asyncio.run(main())