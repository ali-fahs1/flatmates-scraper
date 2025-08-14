import re
from camoufox.sync_api import Camoufox
import concurrent.futures
import time
import random
import csv
from itertools import zip_longest
start_time = time.time()  # start timer
max_retries = 5
locations=[]
room_nbs=[]
people_nbs=[]
prices=[]
People_lookings=[]
Rooms_offereds=[]
errors=[]



def read_the_data():
    with open("entries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        column_values = [row["data"] for row in reader]
        return column_values


def save_data(room_nbs,people_nbs,prices,People_lookings,Rooms_offereds,locations):
    columns = zip_longest(room_nbs, people_nbs, prices,People_lookings,Rooms_offereds,locations)  
    with open("output.csv", "w", newline="",encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['room_nbs', 'people_nbs', 'prices','People_lookings','Rooms_offereds','locations'])  # write headers first
        writer.writerows(columns)

    
def save_error(page):
      with open("error.csv", "w", newline="",encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['error'])  # write headers first
        writer.writerows([page])

def scrape_room( entry):
    print('scrape_room')
    with Camoufox(headless=True,block_images=True, i_know_what_im_doing=True) as browser:
        for a in range(max_retries):
            try:
                url = f'https://flatmates.com.au/rooms/{entry}?page=1'
                page = browser.new_page()
                page.goto(url)
                page.wait_for_selector("div.styles__legend___JXfb5")
                tag = page.query_selector("div.styles__legend___JXfb5").inner_html()
                page.close()
                match = re.search(r"of (\d+)", tag)
                return int(match.group(1)) if match else 0
            except:
                time.sleep(random.uniform(1,3))
        return None

def scrape_people( entry):
    print('scrape_people')
    with Camoufox(headless=True,block_images=True, i_know_what_im_doing=True) as browser:
        for b in range(max_retries):
            try:
                page = browser.new_page()
                url = f'https://flatmates.com.au/people/{entry}?page=1'
                page.goto(url)
                page.wait_for_selector("div.styles__legend___JXfb5")
                tag = page.query_selector("div.styles__legend___JXfb5").inner_html()
                page.close()
                match = re.search(r"of (\d+)", tag)
                return int(match.group(1)) if match else 0
            except:
                time.sleep(random.uniform(1,3))
        return None

def scrape_value( entry):
    print('scrape_value')
    with Camoufox(headless=True,block_images=True, i_know_what_im_doing=True) as browser:
        for c in range(max_retries):
            try:
                page = browser.new_page()
                url = f'https://flatmates.com.au/value-my-room/{entry}'
                page.goto(url)
                page.wait_for_selector("div.average-rent")
                
                price_tag_elem = page.query_selector("span.average-rent-number")
                price = '$'+re.search(r">(\d+)", price_tag_elem.inner_html()).group(1) if price_tag_elem else 'None'
                
                people_elem = page.query_selector("td.people-looking-chart")
                People_looking = people_elem.inner_html() if people_elem else 'None'
                
                rooms_elem = page.query_selector("td.rooms-offered-chart")
                Rooms_offered = rooms_elem.inner_html() if rooms_elem else 'None'
                
                page.close()
                return price, People_looking, Rooms_offered
            except:
                time.sleep(random.uniform(1,3))
        return None,None,None

# -----------------------------
# Main scraping per location
# -----------------------------
def scrape_location(entry):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_room = executor.submit(scrape_room, entry)
        future_people = executor.submit(scrape_people, entry)
        future_value = executor.submit(scrape_value, entry)
        
        room_nb = future_room.result()
        people_nb = future_people.result()
        price, People_looking, Rooms_offered = future_value.result()
    l=[room_nb, people_nb, price, People_looking, Rooms_offered,entry]
    print(room_nb, people_nb, price, People_looking, Rooms_offered,entry)

    if None not in l:
        locations.append(entry)
        room_nbs.append(room_nb)
        people_nbs.append(people_nb)
        prices.append(price)
        People_lookings.append(People_looking)
        Rooms_offereds.append(Rooms_offered)
    else:
      errors.append(entry)

# -----------------------------
# Running all locations
# -----------------------------


for loc in read_the_data():
    scrape_location(loc)

save_data(room_nbs,people_nbs,prices,People_lookings,Rooms_offereds,locations)
save_error(errors)


end_time = time.time()
elapsed_time = end_time - start_time
print(f"Script took {elapsed_time:.2f} seconds")