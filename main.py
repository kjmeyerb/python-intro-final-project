import requests
import os
import argparse
import csv

#run in terminal to activate stored API key:
    #source ~/.bashrc
    #python -c "import os; print(os.getenv('REST_COUNTRIES_API_KEY') is not None)"
        #should return True

API_URL = "https://api.restcountries.com/countries/v5"  # Replace with your chosen API endpoint

def fetch_data():
    API_KEY = os.environ.get("REST_COUNTRIES_API_KEY")
    if not API_KEY:
        print("No API key found. Set REST_COUNTRIES_API_KEY and try again.")

    headers = {"Authorization": f"Bearer {API_KEY}"}

    try:
        response = requests.get(API_URL, headers=headers)
        response.raise_for_status()
        return response.json()["data"]["objects"]
    except requests.exceptions.RequestException as e:
        print(f"Error could not fetch data: {e}")
        return []

def process_data(records):
    country_code_dict = {record.get("codes", {}).get("alpha_3"):
                        record.get("names", {}).get("common","Unknown")
                        for record in records}
    results = []
    for record in records:
        results.append({
            "name": record.get("names", {}).get("common") or "Unknown",
            "region": record.get("region") or "Unknown",
            "languages": [lang["name"] for lang in record.get("languages") or []] or ["Unknown"],
            "borders": [country_code_dict.get(code,code)
                for code in record.get("borders") or []] or ["None"],
            "code": record.get("codes", {}).get("alpha_3", "Unknown") or "None",
        })
    return results

def language_set(results):
    return sorted({language.title() for record in results
                         for language in record["languages"]})

def display_by_language(results, language):
    print(f"\nCountries where {language} is spoken:")
    for country in results:
        if language in country["languages"]:
            print(f"{country["name"]}"
                f"\n\tRegion: {country["region"]}"
                f"\n\tBorders: {", ".join(country["borders"])}"
                f"\n\tOfficial Languages: {", ".join(country["languages"])}")

def is_valid(result):
    return result["name"] != "Unknown"

def scrubbed(value):
    return "" if value in (None, "Unknown", "None", ["Unknown"], ["None"]) else value

def clean_data(results):
    cleaned = []
    for r in results:
        if is_valid(r):
            cleaned.append({
                "name": scrubbed(r["name"]),
                "region": scrubbed(r["region"]),
                "languages": ", ".join(scrubbed(r["languages"])),
                "borders": ", ".join(scrubbed(r["borders"])),
                "code": scrubbed(r["code"]),
            })
    return cleaned

def export_to_csv(cleaned, filename):
    if not cleaned:
        print("No records to export.")
        return
    
    fieldnames = list(cleaned[0].keys())

    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)

    print(f"Exported {len(cleaned)} records to {filename}.")

def main():    
    data = fetch_data()
    results = process_data(data)
    if not results:
        print("No data returned.")
        return
    else:
        print(f"Fetched {len(results)} records.")
    
    parser = argparse.ArgumentParser(description="Query country data by language.")
    parser.add_argument("language", type=str.title, choices=language_set(results), help=f"Choose a language.")
    args = parser.parse_args()

    display_by_language(results, args.language)

    # while True:
    #     language = input(f"Filter countries by language. Available languages: {", ".join(language_set(results))}"
    #                      "\nChoose an available language: ").title()
    #     if not language:
    #         print(f"\nPlease enter a value.\n")
    #     elif language in (language_set(results)):
    #         display_by_language(results, language)
    #         return
    #     else:
    #         print(f"\nNot an available language. Try again.\n")
    filename="output.csv"
    export_to_csv(clean_data(results), filename)
             
if __name__ == "__main__":
    main()
