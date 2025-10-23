from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import requests

import asyncio




async def init_driver():
    driver = webdriver.Firefox()

    url = "https://2ch.org/a/"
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
        if link.split(".")[-1] == "webm":
            videos.append(link)
        else:
            images.append(link)

    print(f"images: {len(images)}\n videos: {len(videos)}\n")
    return images, videos
    


async def main():
    try:
        driver, wish = await init_driver()
        all_media = await get_elements(driver, wish)
        images, videos = await sort_by_type(all_media)
    except Exception as e:
        print(f"Error {e}")
    finally:
        if 'driver' in locals():
            driver.quit()




if __name__ == "__main__":
    asyncio.run(main())