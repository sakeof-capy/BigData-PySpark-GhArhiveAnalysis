#!/bin/bash

DEFAULT_START_DATE="2024-09-15"
DEFAULT_END_DATE="2024-09-30"
OUTPUT_DIR="./gharchive_data"

START_DATE="${1:-$DEFAULT_START_DATE}"
END_DATE="${2:-$DEFAULT_END_DATE}"

mkdir -p "$OUTPUT_DIR"

current_date="$START_DATE"
while [ "$current_date" != "$END_DATE" ]; do
    for hour in {0..23}; do
        hour_padded=$(printf "%d" $hour)
        file_url="https://data.gharchive.org/${current_date}-${hour_padded}.json.gz"
        output_file="${OUTPUT_DIR}/${current_date}-${hour_padded}.json.gz"

        if [ ! -f "$output_file" ]; then
            echo "Downloading $file_url..."
            wget -q "$file_url" -O "$output_file"
            if [ $? -eq 0 ]; then
                echo "OK: $output_file"
            else
                echo "Error downloading $file_url"
            fi
        else
            echo "File $output_file already exists, skipping..."
        fi
    done

    current_date=$(date -I -d "$current_date + 1 day")
done

echo "Download complete. Data saved to $OUTPUT_DIR"
