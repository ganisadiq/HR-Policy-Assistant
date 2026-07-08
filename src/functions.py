import json

with open(r'C:\Users\ganisadiq\Projects\Azure\HR-Policy-Assistant\data\hr_policy.json', 'r') as file:
    data = json.load(file)
    
def search_policies(policy:str):
    for category,detail in data.items():
        for policy_name, policies in detail.items():
            if policies['title'].lower( ) == policy.lower():
                return policies['description']
    return "Sorry, I couldn't find that policy."
