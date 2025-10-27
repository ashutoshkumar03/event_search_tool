# Event Search Tool

A Python script that searches for events in a specific city using multiple APIs (Eventbrite and Luma).

## Features

- Search events by city and keyword
- Flexible date range options (today, this week, next month, custom range)
- Multiple API sources (Eventbrite and Luma)
- Colored console output
- Error handling for API failures
- Results sorted by date, relevance, and cost
- Maximum 50 events displayed

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Edit the `api_keys.json` file and replace the placeholder values with your actual API keys:

```json
{
    "eventbrite": "YOUR_ACTUAL_EVENTBRITE_TOKEN",
    "luma": "YOUR_ACTUAL_LUMA_API_KEY"
}
```

#### Getting API Keys:

**Eventbrite:**
1. Go to https://www.eventbrite.com/platform/api-keys/
2. Sign up/Login to your Eventbrite account
3. Click "Create API Key"
4. Fill out the form and get your Personal OAuth Token

**Luma:**
1. Go to https://lu.ma/developers
2. Sign up/Login to your Luma account
3. Navigate to API section
4. Generate an API key for your application

### 3. Run the Script

```bash
python event_search.py
```

## Usage

The script will prompt you for:
1. **City**: The city where you want to search for events
2. **Keyword**: Search term for events (e.g., "tech", "music", "food")
3. **Date Range**: Choose from predefined options or enter custom dates

## Example Output

```
=== EVENT SEARCH RESULTS ===
City: San Francisco | Keyword: tech | Date Range: 2024-01-01 to 2024-12-31

1. Tech Conference 2024
   Date: 2024-03-15
   Time: 09:00 AM - 05:00 PM
   Cost: $150
   Location: Moscone Center, San Francisco
   Source: Eventbrite
   Registration: https://eventbrite.com/...

2. Startup Meetup
   Date: 2024-03-20
   Time: 06:00 PM - 08:00 PM
   Cost: Free
   Location: N/A
   Source: Luma
   Registration: https://lu.ma/...
```

## Error Handling

- If one API fails, the script continues with the other API
- Missing event information is displayed as "N/A"
- API errors are shown at the top of the results
- Invalid date ranges are rejected (maximum 1 year)

## File Structure

```
event_search_tool/
├── event_search.py      # Main script
├── api_keys.json        # API keys configuration
├── requirements.txt     # Python dependencies
└── README.md           # This file
```
