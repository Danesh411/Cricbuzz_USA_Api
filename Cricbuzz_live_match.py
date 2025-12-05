import math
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


def overs_to_balls(over):
    over = float(over)  # convert from string to float if needed
    full_overs = int(over)
    remaining_balls = round((over - full_overs) * 10)
    total_balls = full_overs * 6 + remaining_balls
    return total_balls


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

    current_inning_check = _.get(data ,"miniscore.inningsId","N/A")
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


    over_check = _.get(data,"miniscore.ppData.pp_1.ppOversTo","N/A")


    addition_content_check = data_html.xpath('//div[@class="cb-billing-plans-text cb-team-lft-item"]/h1/text()').get()
    addition_content_split = addition_content_check.split(" vs ")
    team_1 = _.get(data, "matchHeader.team1.name","")
    if not team_1:
        team_1 = addition_content_split[0].strip()

    team_2 = _.get(data, "matchHeader.team2.name","")
    if not team_2:
        team_2 = (addition_content_split[1].split(",")[0]).strip()


    winning_team_check = _.get(data,"matchHeader.result.winningTeam","N/A")

    tournament_name = _.get(data, "matchHeader.seriesDesc","")
    if not tournament_name:
        tournament_name = data_html.xpath('//*[contains(text(),"Series: ")]/following-sibling::a/@title').get()

    team_1_score_check = _.get(data, "miniscore.matchScoreDetails.inningsScoreList[1].score","")
    team_1_wicket_check = _.get(data, "miniscore.matchScoreDetails.inningsScoreList[1].wickets","")
    team_1_over_check = _.get(data, "miniscore.matchScoreDetails.inningsScoreList[1].overs","")
    team_1_score = f"{team_1_score_check}/{team_1_wicket_check} ({team_1_over_check} Ov)"

    team_2_score_check = _.get(data, "miniscore.matchScoreDetails.inningsScoreList[0].score", "")
    team_2_wicket_check = _.get(data, "miniscore.matchScoreDetails.inningsScoreList[0].wickets", "")
    team_2_over_check = _.get(data, "miniscore.matchScoreDetails.inningsScoreList[0].overs", "")
    team_2_score = f"{team_2_score_check}/{team_2_wicket_check} ({team_2_over_check} Ov)"


    toss_details_winnername_check = _.get(data,'matchHeader.tossResults.tossWinnerName',"")
    toss_details_decision_check = _.get(data,'matchHeader.tossResults.decision',"")
    toss_details = f"{toss_details_winnername_check} won the toss and elected to {toss_details_decision_check}"

    team_1_innings_dict = {}
    team_1_innings_dict['team_id'] = "N/A"
    team_1_innings_dict['inning'] = _.get(data,'miniscore.matchScoreDetails.inningsScoreList[1].inningsId',"N/A")
    team_1_innings_dict['inning_start_time'] = "N/A"
    team_1_innings_dict['inning_end_time'] = "N/A"
    team_1_innings_dict['inning_end_time'] = "N/A"
    team_1_innings_dict['total_run'] = team_1_score_check
    team_1_innings_dict['total_wicket'] = team_1_wicket_check
    team_1_innings_dict['overs_played'] = team_1_score
    team_1_innings_dict['summary'] = {
        "score" : team_1_score_check,
        "over" : team_1_over_check,
        "ball" : _.get(data,"miniscore.matchScoreDetails.inningsScoreList[1].ballNbr","N/A"),
        "rr" : "0.00",
    }

    team_2_innings_dict = {}
    team_2_innings_dict['team_id'] = "N/A"
    team_2_innings_dict['inning'] = _.get(data, 'miniscore.matchScoreDetails.inningsScoreList[0].inningsId', "N/A")
    team_2_innings_dict['inning_start_time'] = "N/A"
    team_2_innings_dict['inning_end_time'] = "N/A"
    team_2_innings_dict['inning_end_time'] = "N/A"
    team_2_innings_dict['total_run'] = team_2_score_check
    team_2_innings_dict['total_wicket'] = team_2_wicket_check
    team_2_innings_dict['overs_played'] = team_2_score
    team_2_innings_dict['summary'] = {
        "score": team_2_score_check,
        "over": team_2_over_check,
        "ball": _.get(data, "miniscore.matchScoreDetails.inningsScoreList[0].ballNbr", "N/A"),
        "rr": "0.00",
    }

    commentary_dict = {}
    commentary_dict['commentary'] = {
        "success": True,
        "data": {
            "comment" : _.get(data,"commentaryList[0].commText","N/A"),
        }
    }

    scorecard_dict = {}

    batsmen = {}
    striker = {
        "name": _.get(data,"miniscore.batsmanStriker.batName","N/A"),
        "runs": _.get(data,"miniscore.batsmanStriker.batRuns","N/A"),
        "balls": _.get(data,"miniscore.batsmanStriker.batBalls","N/A"),
        "fours": _.get(data,"miniscore.batsmanStriker.batFours","N/A"),
        "sixes": _.get(data,"miniscore.batsmanStriker.batSixes","N/A"),
        "inning": _.get(data,"miniscore.inningsId","N/A"),
        "strike_rate": _.get(data,"miniscore.batsmanStriker.batStrikeRate","N/A"),
    }
    non_striker = {
        "name": _.get(data, "miniscore.batsmanNonStriker.batName", "N/A"),
        "runs": _.get(data, "miniscore.batsmanNonStriker.batRuns", "N/A"),
        "balls": _.get(data, "miniscore.batsmanNonStriker.batBalls", "N/A"),
        "fours": _.get(data, "miniscore.batsmanNonStriker.batFours", "N/A"),
        "sixes": _.get(data, "miniscore.batsmanNonStriker.batSixes", "N/A"),
        "inning": _.get(data, "miniscore.inningsId", "N/A"),
        "strike_rate": _.get(data, "miniscore.batsmanNonStriker.batStrikeRate", "N/A"),
    }
    batsmen['striker'] = striker
    batsmen['non_striker'] = non_striker

    NoOFbows = overs_to_balls(_.get(data,"miniscore.bowlerStriker.bowlOvs","N/A"))

    bowler = {
        "name": _.get(data,"miniscore.bowlerStriker.bowlName","N/A"),
        "overs": _.get(data,"miniscore.bowlerStriker.bowlOvs","N/A"),
        "balls": NoOFbows,
        "maidens": "N/A",
        "runs_conceded": _.get(data,"miniscore.bowlerStriker.bowlRuns","N/A"),
        "wickets": _.get(data,"miniscore.bowlerStriker.bowlWides","N/A"),
        "zeros": "N/A",
        "fours": "N/A",
        "sixes": "N/A",
        "wide": _.get(data,"miniscore.bowlerStriker.bowlWides","N/A"),
        "noball": _.get(data,"miniscore.bowlerStriker.bowlNoballs","N/A"),
        "economy_rate": "0.00",
        "inning": _.get(data,"miniscore.inningsId","N/A")
    }


    scorecard_dict['batsmen'] = batsmen
    scorecard_dict['bowler'] = bowler



    item['url'] = link
    item['match_id'] = split_id
    item['match_inning'] = 'N/A'
    item['ball_type'] = "N/A"
    item['current_inning'] = current_inning_check
    item['match_start_time'] = match_start_time
    item['match_end_time'] = "N/A"
    item['city_name'] = city_name_check
    item['ground_name'] = (ground_name_check.replace(",","")).strip()
    item['overs'] = over_check
    item['winning_team'] = winning_team_check if winning_team_check else "N/A"
    item['match_result'] = winning_team_check if winning_team_check else "N/A"
    item['team_1'] = team_1.strip()
    item['team_1_logo'] = 'N/A'
    item['team_2'] = team_2.strip()
    item['team_2_logo'] = 'N/A'
    item['match_status'] = 'live'
    item['tournament_name'] = tournament_name
    item['match_summary'] = "N/A"
    item['team_1_score'] = team_1_score
    item['team_2_score'] = team_2_score
    item['toss_details'] = toss_details
    item['team_1_innings'] = team_1_innings_dict
    item['team_2_innings'] = team_2_innings_dict
    item['commentary'] = commentary_dict
    item['scorecard'] = scorecard_dict
    result.append(item)

def cric_current_matches():
    response = requests.get('https://www.cricbuzz.com/cricket-match/live-scores',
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
#     # st_tm = time.time()
#     upcoming()
#     print(result)
#     # print(time.time() - st_tm)