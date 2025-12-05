import time
import pydash as _
from parsel import Selector
from curl_cffi import requests
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

headers = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'max-age=0',
    'priority': 'u=0, i',
    'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
}

result = []
def upcoming_dataExtractor(link):
    item = {}

    split_id = link.split('/live-cricket-scores/')[-1].split("/")[0]
    try:
        match_url = f'https://www.cricbuzz.com/api/cricket-match/commentary/{split_id}'
        response_json = requests.get(match_url,
                                     headers=headers,
                                     impersonate="chrome120",
                                     )
        response_html = requests.get(link,
                                     headers=headers,
                                     impersonate="chrome120",
                                     )

        data = response_json.json() if response_json.text != '' else {}
        data_html = Selector(response_html.text)
    except ValueError as e:
        print("Error parsing JSON:", e)
        data = {}

    match_start_time_check =  _.get(data, "matchHeader.matchStartTimestamp","")
    if match_start_time_check:
        timestamp_s = match_start_time_check / 1000
        dt = datetime.fromtimestamp(timestamp_s, tz=timezone.utc)
        match_start_time = dt.isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    if not match_start_time_check:
        match_start_time_check = data_html.xpath('//span[@itemprop="startDate"]/@content').get()
        match_start_time = match_start_time_check.replace("+00:00",".000Z")


    city_name_check = data_html.xpath('//span[@itemprop="address"]/span/text()').get()
    ground_name_check = data_html.xpath('//a[@itemprop="location"]//span[@itemprop="name"]//text()').get()

    addition_content_check = data_html.xpath('//div[@class="cb-billing-plans-text cb-team-lft-item"]/h1/text()').get()
    addition_content_split = addition_content_check.split(" vs ")
    team_1 = _.get(data, "matchHeader.team1.name","")
    if not team_1:
        team_1 = addition_content_split[0].strip()

    team_2 = _.get(data, "matchHeader.team2.name","")
    if not team_2:
        team_2 = (addition_content_split[1].split(",")[0]).strip()

    # tournament_name = data.get('matchHeader').get('seriesDesc')
    tournament_name = _.get(data, "matchHeader.seriesDesc","")
    if not tournament_name:
        tournament_name = data_html.xpath('//*[contains(text(),"Series: ")]/following-sibling::a/@title').get()

    item['url'] = link
    item['match_id'] = split_id
    item['match_inning'] =1
    item['ball_type'] = "N/A"
    item['match_start_time'] = match_start_time
    item['match_end_time'] = "N/A"
    item['city_name'] = city_name_check
    item['ground_name'] = (ground_name_check.replace(",","")).strip()
    item['overs'] = "N/A"
    item['team_1'] = team_1.strip()
    item['team_1_logo'] = 'N/A'
    item['team_2'] = team_2.strip()
    item['team_2_logo'] = 'N/A'
    item['match_status'] = 'upcoming'
    item['tournament_name'] = tournament_name
    item['toss_details'] = "N/A"
    result.append(item)

def cric_upcoming_matches():
    response = requests.get('https://www.cricbuzz.com/cricket-match/live-scores/upcoming-matches',
                            headers=headers,
                            impersonate="chrome120",
                            )

    my_selector = Selector(response.text)

    all_upcoming_matches_link = my_selector.xpath("//a[@class='text-hvr-underline text-bold']/@href").getall()
    if all_upcoming_matches_link:
        base_url = "https://www.cricbuzz.com"
        updated_listing = [base_url + link for link in all_upcoming_matches_link]
        with ThreadPoolExecutor(max_workers=10) as executor:
            list(executor.map(upcoming_dataExtractor, updated_listing))
    else:
        return "No upcoming Matches Available"

    return result
# if __name__ == '__main__':
#     st_tm = time.time()
#     upcoming()
#     print(result)