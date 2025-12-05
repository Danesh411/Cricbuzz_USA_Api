import requests
import json
from datetime import datetime
from parsel import Selector
cookies = {
    'cb_config': '%7B%7D',
    'cbzads': 'IN|not_set|GJ|not_set',
    'cbgeo': 'IN',
    '_gid': 'GA1.2.1007107178.1757918712',
    'WZRK_G': 'cf7cc23369e741118c1540c61449132c',
    '_col_uuid': '95e8d375-671c-4dc5-9c2f-b3a0cba2ebdc-1o9qk',
    '_cc_id': 'c9ef5000d4ec2daebe20cd4225ad4ca3',
    'panoramaId_expiry': '1758005113528',
    'panoramaId': 'ac0b16a4f1c403c89830d5f28476a9fb927a27cb2a1c6fcafd6eb3ff6489e123',
    'panoramaIdType': 'panoDevice',
    'cto_bundle': 'AzY6t19iNXdyOGw4R3ZsR0c0dU0lMkIyRmU4QTh2OSUyQnFWdnU2SUJvNFBqcmVsJTJGdjdkODZkNXkzVFJldERLbmpXRzFHcFdOMkxUZGNuSTNmSkNBOHdpV0EwcTVQdXNCMENmQU43JTJGc1VMOWtBUWtMMTNFRmtyUTN6WWN4QWIwVFNEY3Uyc3ZzeU1xdm41ZWVUR2xaRiUyRjAweDFkMFZBJTNEJTNE',
    '__gads': 'ID=8137f8e69686c81f:T=1757918713:RT=1757939863:S=ALNI_MZ2uGh1elj59FHpAIvSCJbQbPMQhg',
    '__gpi': 'UID=00001034e667c9e7:T=1757918713:RT=1757939863:S=ALNI_MaKe7YyT8Bq5woACPAEGPv6UKc71w',
    '__eoi': 'ID=d48696fd525fc24a:T=1757918713:RT=1757939863:S=AA-AfjasgtgwBCyYjiB89W_H9Pm_',
    '_ga': 'GA1.1.72267825.1757918712',
    'WZRK_S_R5K-RKZ-896Z': '%7B%22p%22%3A16%2C%22s%22%3A1757939863%2C%22t%22%3A1757940000%7D',
    'FCNEC': '%5B%5B%22AKsRol9ETAUcmfvE0IjvWUJvvtG-uGCCiQDN7ueWHj-7Rxn63eQ9uVIWR3hPJLEfk5k2MgWTqnWB8LZe9PRM-88FAkBK_uJMzrB_VZyE0hauqtvka7SOhJYcAQdBa-SiRwqE7CgRu0gVJmo9Xt8kaRQzvwemB2-u1w%3D%3D%22%5D%5D',
    '_ga_4H06J8XXQH': 'GS2.1.s1757939862$o4$g1$t1757940072$j60$l0$h0',
}

headers = {
    'accept': 'application/json, text/plain, */*',
    'accept-language': 'en-US,en;q=0.9',
    'priority': 'u=1, i',
    'referer': 'https://www.cricbuzz.com/live-cricket-scores/134711/zim-vs-nam-1st-t20i-namibia-tour-of-zimbabwe-2025',
    'sec-ch-ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36',
    # 'cookie': 'cb_config=%7B%7D; cbzads=IN|not_set|GJ|not_set; cbgeo=IN; _gid=GA1.2.1007107178.1757918712; WZRK_G=cf7cc23369e741118c1540c61449132c; _col_uuid=95e8d375-671c-4dc5-9c2f-b3a0cba2ebdc-1o9qk; _cc_id=c9ef5000d4ec2daebe20cd4225ad4ca3; panoramaId_expiry=1758005113528; panoramaId=ac0b16a4f1c403c89830d5f28476a9fb927a27cb2a1c6fcafd6eb3ff6489e123; panoramaIdType=panoDevice; cto_bundle=AzY6t19iNXdyOGw4R3ZsR0c0dU0lMkIyRmU4QTh2OSUyQnFWdnU2SUJvNFBqcmVsJTJGdjdkODZkNXkzVFJldERLbmpXRzFHcFdOMkxUZGNuSTNmSkNBOHdpV0EwcTVQdXNCMENmQU43JTJGc1VMOWtBUWtMMTNFRmtyUTN6WWN4QWIwVFNEY3Uyc3ZzeU1xdm41ZWVUR2xaRiUyRjAweDFkMFZBJTNEJTNE; __gads=ID=8137f8e69686c81f:T=1757918713:RT=1757939863:S=ALNI_MZ2uGh1elj59FHpAIvSCJbQbPMQhg; __gpi=UID=00001034e667c9e7:T=1757918713:RT=1757939863:S=ALNI_MaKe7YyT8Bq5woACPAEGPv6UKc71w; __eoi=ID=d48696fd525fc24a:T=1757918713:RT=1757939863:S=AA-AfjasgtgwBCyYjiB89W_H9Pm_; _ga=GA1.1.72267825.1757918712; WZRK_S_R5K-RKZ-896Z=%7B%22p%22%3A16%2C%22s%22%3A1757939863%2C%22t%22%3A1757940000%7D; FCNEC=%5B%5B%22AKsRol9ETAUcmfvE0IjvWUJvvtG-uGCCiQDN7ueWHj-7Rxn63eQ9uVIWR3hPJLEfk5k2MgWTqnWB8LZe9PRM-88FAkBK_uJMzrB_VZyE0hauqtvka7SOhJYcAQdBa-SiRwqE7CgRu0gVJmo9Xt8kaRQzvwemB2-u1w%3D%3D%22%5D%5D; _ga_4H06J8XXQH=GS2.1.s1757939862$o4$g1$t1757940072$j60$l0$h0',
}

response = requests.get('https://www.cricbuzz.com/api/cricket-match/commentary/116498', cookies=cookies, headers=headers)
print(response.status_code)
data=response.json()
with open("data.json","w") as f:
    json.dump(data,f,indent=4)


source_json=data

# Extract relevant data from the source JSONs
match_header = source_json["matchHeader"]
miniscore = source_json["miniscore"]
commentary_list = source_json["commentaryList"]

inning_data = miniscore['matchScoreDetails']['inningsScoreList']

# Prepare the target structure
target_match = {
    "url": f"https://cricheroes.com/scorecard/{match_header['matchId']}/match/live",
    "match_id": match_header["matchId"],
    "match_inning": miniscore["inningsId"],
    "ball_type": match_header["matchFormat"],
    "current_inning": miniscore["inningsId"],
    "match_start_time": datetime.utcfromtimestamp(match_header["matchStartTimestamp"] / 1000).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
    "match_end_time": datetime.utcfromtimestamp(match_header["matchCompleteTimestamp"] / 1000).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
    "overs": miniscore["overs"],
    "winning_team": match_header["result"]["winningTeam"],
    "team_1": match_header["team1"]["name"],
    "team_2": match_header["team2"]["name"],
    "match_status": match_header["status"],
    "tournament_name": match_header["seriesName"],
    "match_summary": match_header["status"],
    "toss_details": f"{match_header['tossResults']['tossWinnerName']} won the toss and elected to {match_header['tossResults']['decision'].lower()}",
    "team_1_innings": { 
        # "team_name": innings["batTeamName"],
       
        
        "commentary": [
            {
                "inning": commentary["inningsId"],
                "current_over": commentary["overNumber"],
                "ball": f"{commentary['overNumber']}.{int(commentary['ballNbr'] % 6)}" if commentary["ballNbr"] % 6 != 0 else f"{commentary['overNumber']}.0",
                "commentary": commentary["commText"]
            }
            for commentary in commentary_list if "overNumber" in commentary
        ]
    }, 
    "team_2_innings": {
        # "team_name": innings["batTeamName"],

        "commentary": []
    },
    "player_details": {
        "team_1": {
            "team_name": match_header["team1"]["name"],
            "players": []
        },
        "team_2": {
            "team_name": match_header["team2"]["name"],
            "players": []
        }
    }
}

with open("comentary.json","w") as f:
    json.dump(target_match,f,indent=4)
print("data write into comentary.json")