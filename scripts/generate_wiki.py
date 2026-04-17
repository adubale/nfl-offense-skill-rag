import os
import pandas as pd
import requests
import time

CSV_PATH = "data/processed/players.csv"
OUTPUT_DIR = "wiki/players"
PROMPT_PATH = "prompts/player_prompt.txt"
COMPARISON_PROMPT_PATH = "prompts/comparison_prompt.txt"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "devstral-small-2:24b-cloud"

MAX_PLAYERS = 40
DELAY = 0.5

RUN_PLAYERS = False
RUN_COMPARISONS = False
RUN_INDEX = True

os.makedirs(OUTPUT_DIR, exist_ok=True)

dataframe = pd.read_csv(CSV_PATH)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    PROMPT_TEMPLATE = file.read()

with open(COMPARISON_PROMPT_PATH, "r", encoding="utf-8") as file:
    COMPARISON_PROMPT_TEMPLATE = file.read()


def build_prompt(player_name, player_data_df):
    table_str = player_data_df.to_string(index=False)

    return PROMPT_TEMPLATE.format(
        player_name=player_name,
        player_data=table_str
    )


def query_ollama(user_prompt):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": user_prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()
        return response.json().get("response", "")

    except Exception as err:
        print(f"LLM error: {err}")
        return None


def safe_filename(name):
    return (
        name.lower()
        .replace(" ", "_")
        .replace(".", "")
        .replace("'", "")
    )


def generate_players():
    player_list = (
        dataframe.groupby("player")
        .size()
        .sort_values(ascending=False)
        .head(MAX_PLAYERS)
        .index
    )

    print(f"Generating wiki pages for {len(player_list)} players...\n")

    for player_name in player_list:
        player_data_df = dataframe[dataframe["player"] == player_name]

        if len(player_data_df) == 0:
            continue

        prompt_text = build_prompt(player_name, player_data_df)
        generated_markdown = query_ollama(prompt_text)

        if generated_markdown is None:
            print(f"Skipped: {player_name}")
            continue

        filename = safe_filename(player_name)
        output_path = os.path.join(OUTPUT_DIR, f"{filename}.md")

        try:
            with open(output_path, "w", encoding="utf-8") as output_file:
                output_file.write(generated_markdown)

            print(f"Generated: {player_name}")

        except Exception as file_err:
            print(f"File write error for {player_name}: {file_err}")

        time.sleep(DELAY)

    print("\nDone.")


def generate_comparison_page():
    os.makedirs("wiki/comparisons", exist_ok=True)

    sample_df = dataframe.head(100)
    table_str = sample_df.to_string(index=False)

    prompt_text = COMPARISON_PROMPT_TEMPLATE.format(data=table_str)

    result = query_ollama(prompt_text)

    if result:
        with open("wiki/comparisons/player_archetypes.md", "w", encoding="utf-8") as f:
            f.write(result)

        print("Generated comparison page")

def generate_index():
    os.makedirs("wiki", exist_ok=True)

    player_files = os.listdir("wiki/players")

    lines = ["# NFL Analytics Wiki\n\n", "## Players\n"]

    for file in sorted(player_files):
        name = file.replace(".md", "")
        lines.append(f"- [{name}](players/{name}.md)\n")

    lines.append("\n## Comparisons\n")
    lines.append("- [[player_archetypes]]\n")

    with open("wiki/index.md", "w", encoding="utf-8") as f:
        f.writelines(lines)

    print("Generated index")

def main():
    if RUN_PLAYERS:
        generate_players()

    if RUN_COMPARISONS:
        generate_comparison_page()

    if RUN_INDEX:
        generate_index()


if __name__ == "__main__":
    main()