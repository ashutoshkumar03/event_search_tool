#!/usr/bin/env python3
"""
Event Search Script
Searches for events in a specific city using Eventbrite and Luma APIs
"""

import json
import requests
import sys
from datetime import datetime, timedelta
from dateutil import parser
from colorama import init, Fore, Style

# Initialize colorama for colored output
init()

class EventSearch:
    def __init__(self):
        self.api_keys = self.load_api_keys()
        self.events = []
        self.errors = []
        
    def load_api_keys(self):
        """Load API keys from config file"""
        try:
            with open('api_keys.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"{Fore.RED}Error: api_keys.json file not found!")
            print(f"Please create the file with your API keys.{Style.RESET_ALL}")
            sys.exit(1)
        except json.JSONDecodeError:
            print(f"{Fore.RED}Error: Invalid JSON in api_keys.json{Style.RESET_ALL}")
            sys.exit(1)
    
    def get_user_input(self):
        """Get search parameters from user"""
        print(f"{Fore.CYAN}=== Event Search Tool ==={Style.RESET_ALL}")
        print()
        
        # Get city
        city = input("Enter city: ").strip()
        if not city:
            print(f"{Fore.RED}City is required!{Style.RESET_ALL}")
            sys.exit(1)
        
        # Get keyword
        keyword = input("Enter keyword: ").strip()
        if not keyword:
            print(f"{Fore.RED}Keyword is required!{Style.RESET_ALL}")
            sys.exit(1)
        
        # Get date range
        print("\nDate range options:")
        print("1. Today")
        print("2. This week")
        print("3. Next week")
        print("4. This month")
        print("5. Next month")
        print("6. Custom date range")
        
        choice = input("Choose option (1-6): ").strip()
        
        start_date, end_date = self.get_date_range(choice)
        
        return city, keyword, start_date, end_date
    
    def get_date_range(self, choice):
        """Get date range based on user choice"""
        today = datetime.now().date()
        
        if choice == "1":  # Today
            return today, today
        elif choice == "2":  # This week
            start = today
            end = today + timedelta(days=6)
            return start, end
        elif choice == "3":  # Next week
            start = today + timedelta(days=7)
            end = start + timedelta(days=6)
            return start, end
        elif choice == "4":  # This month
            start = today.replace(day=1)
            if today.month == 12:
                end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
            return start, end
        elif choice == "5":  # Next month
            if today.month == 12:
                start = today.replace(year=today.year + 1, month=1, day=1)
                end = today.replace(year=today.year + 1, month=2, day=1) - timedelta(days=1)
            else:
                start = today.replace(month=today.month + 1, day=1)
                if today.month == 11:
                    end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
                else:
                    end = today.replace(month=today.month + 2, day=1) - timedelta(days=1)
            return start, end
        elif choice == "6":  # Custom range
            try:
                start_str = input("Enter start date (YYYY-MM-DD): ").strip()
                end_str = input("Enter end date (YYYY-MM-DD): ").strip()
                
                start_date = parser.parse(start_str).date()
                end_date = parser.parse(end_str).date()
                
                # Check if range is within 1 year
                if (end_date - start_date).days > 365:
                    print(f"{Fore.RED}Error: Date range cannot exceed 1 year!{Style.RESET_ALL}")
                    sys.exit(1)
                
                return start_date, end_date
            except ValueError:
                print(f"{Fore.RED}Error: Invalid date format!{Style.RESET_ALL}")
                sys.exit(1)
        else:
            print(f"{Fore.RED}Invalid choice!{Style.RESET_ALL}")
            sys.exit(1)
    
    def search_eventbrite(self, city, keyword, start_date, end_date):
        """Search events on Eventbrite"""
        try:
            token = self.api_keys.get('eventbrite')
            if not token or token == "YOUR_EVENTBRITE_TOKEN_HERE":
                self.errors.append("Eventbrite: API key not configured")
                return
            
            # Eventbrite API endpoint
            url = "https://www.eventbriteapi.com/v3/events/search/"
            
            params = {
                'q': keyword,
                'location.address': city,
                'start_date.range_start': start_date.isoformat() + 'T00:00:00',
                'start_date.range_end': end_date.isoformat() + 'T23:59:59',
                'expand': 'venue',
                'status': 'live'
            }
            
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            for event in data.get('events', [])[:25]:  # Limit to 25 per API
                event_data = {
                    'name': event.get('name', {}).get('text', 'N/A'),
                    'date': self.format_eventbrite_date(event.get('start', {})),
                    'time': self.format_eventbrite_time(event.get('start', {})),
                    'cost': self.get_eventbrite_cost(event),
                    'location': self.get_eventbrite_location(event),
                    'registration_url': event.get('url', 'N/A'),
                    'source': 'Eventbrite'
                }
                self.events.append(event_data)
                
        except requests.exceptions.RequestException as e:
            self.errors.append(f"Eventbrite: API request failed - {str(e)}")
        except Exception as e:
            self.errors.append(f"Eventbrite: Unexpected error - {str(e)}")
    
    def search_luma(self, city, keyword, start_date, end_date):
        """Search events on Luma"""
        try:
            api_key = self.api_keys.get('luma')
            if not api_key or api_key == "YOUR_LUMA_API_KEY_HERE":
                self.errors.append("Luma: API key not configured")
                return
            
            # Luma API endpoint (Note: This is a placeholder - actual Luma API may differ)
            url = "https://api.lu.ma/v1/events/search"
            
            params = {
                'query': keyword,
                'location': city,
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            }
            
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            for event in data.get('events', [])[:25]:  # Limit to 25 per API
                event_data = {
                    'name': event.get('name', 'N/A'),
                    'date': self.format_luma_date(event.get('start_time')),
                    'time': self.format_luma_time(event.get('start_time')),
                    'cost': self.get_luma_cost(event),
                    'location': self.get_luma_location(event),
                    'registration_url': event.get('url', 'N/A'),
                    'source': 'Luma'
                }
                self.events.append(event_data)
                
        except requests.exceptions.RequestException as e:
            self.errors.append(f"Luma: API request failed - {str(e)}")
        except Exception as e:
            self.errors.append(f"Luma: Unexpected error - {str(e)}")
    
    def format_eventbrite_date(self, start_data):
        """Format Eventbrite date"""
        try:
            if start_data and 'utc' in start_data:
                dt = parser.parse(start_data['utc'])
                return dt.strftime('%Y-%m-%d')
        except:
            pass
        return 'N/A'
    
    def format_eventbrite_time(self, start_data):
        """Format Eventbrite time"""
        try:
            if start_data and 'utc' in start_data:
                dt = parser.parse(start_data['utc'])
                return dt.strftime('%I:%M %p')
        except:
            pass
        return 'N/A'
    
    def get_eventbrite_cost(self, event):
        """Get Eventbrite cost"""
        try:
            if event.get('is_free'):
                return 'Free'
            # Try to get ticket info
            ticket_classes = event.get('ticket_classes', [])
            if ticket_classes:
                cost = ticket_classes[0].get('cost', {})
                if cost and 'display' in cost:
                    return cost['display']
        except:
            pass
        return 'N/A'
    
    def get_eventbrite_location(self, event):
        """Get Eventbrite location"""
        try:
            venue = event.get('venue', {})
            if venue:
                name = venue.get('name', '')
                address = venue.get('address', {})
                city = address.get('city', '')
                if name and city:
                    return f"{name}, {city}"
                elif name:
                    return name
                elif city:
                    return city
        except:
            pass
        return 'N/A'
    
    def format_luma_date(self, start_time):
        """Format Luma date"""
        try:
            if start_time:
                dt = parser.parse(start_time)
                return dt.strftime('%Y-%m-%d')
        except:
            pass
        return 'N/A'
    
    def format_luma_time(self, start_time):
        """Format Luma time"""
        try:
            if start_time:
                dt = parser.parse(start_time)
                return dt.strftime('%I:%M %p')
        except:
            pass
        return 'N/A'
    
    def get_luma_cost(self, event):
        """Get Luma cost"""
        try:
            if event.get('is_free'):
                return 'Free'
            price = event.get('price')
            if price:
                return f"${price}"
        except:
            pass
        return 'N/A'
    
    def get_luma_location(self, event):
        """Get Luma location"""
        try:
            location = event.get('location', {})
            if location:
                name = location.get('name', '')
                address = location.get('address', '')
                if name and address:
                    return f"{name}, {address}"
                elif name:
                    return name
                elif address:
                    return address
        except:
            pass
        return 'N/A'
    
    def sort_events(self):
        """Sort events by date, then relevance, then cost"""
        def sort_key(event):
            # Parse date for sorting
            try:
                date_str = event['date']
                if date_str != 'N/A':
                    date_obj = parser.parse(date_str).date()
                else:
                    date_obj = datetime.max.date()
            except:
                date_obj = datetime.max.date()
            
            # Cost for sorting (Free events first, then by price)
            cost = event['cost']
            if cost == 'Free':
                cost_sort = 0
            elif cost == 'N/A':
                cost_sort = 999999
            else:
                try:
                    # Extract number from cost string
                    import re
                    numbers = re.findall(r'\d+', cost)
                    cost_sort = int(numbers[0]) if numbers else 999999
                except:
                    cost_sort = 999999
            
            return (date_obj, cost_sort)
        
        self.events.sort(key=sort_key)
    
    def display_results(self, city, keyword, start_date, end_date):
        """Display search results"""
        print(f"\n{Fore.CYAN}=== EVENT SEARCH RESULTS ==={Style.RESET_ALL}")
        print(f"City: {city} | Keyword: {keyword} | Date Range: {start_date} to {end_date}")
        print()
        
        if self.errors:
            print(f"{Fore.YELLOW}API Errors:{Style.RESET_ALL}")
            for error in self.errors:
                print(f"  - {error}")
            print()
        
        if not self.events:
            print(f"{Fore.RED}No events found for your search criteria.{Style.RESET_ALL}")
            return
        
        # Limit to 50 events
        display_events = self.events[:50]
        
        for i, event in enumerate(display_events, 1):
            print(f"{Fore.GREEN}{i}. {event['name']}{Style.RESET_ALL}")
            print(f"   Date: {event['date']}")
            print(f"   Time: {event['time']}")
            print(f"   Cost: {event['cost']}")
            print(f"   Location: {event['location']}")
            print(f"   Source: {event['source']}")
            print(f"   Registration: {event['registration_url']}")
            print()
        
        if len(self.events) > 50:
            print(f"{Fore.YELLOW}Note: Showing first 50 of {len(self.events)} events found.{Style.RESET_ALL}")
    
    def run(self):
        """Main execution function"""
        try:
            city, keyword, start_date, end_date = self.get_user_input()
            
            print(f"\n{Fore.YELLOW}Searching for events...{Style.RESET_ALL}")
            
            # Search both APIs
            self.search_eventbrite(city, keyword, start_date, end_date)
            self.search_luma(city, keyword, start_date, end_date)
            
            # Sort and display results
            self.sort_events()
            self.display_results(city, keyword, start_date, end_date)
            
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Search cancelled by user.{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Unexpected error: {str(e)}{Style.RESET_ALL}")

if __name__ == "__main__":
    search = EventSearch()
    search.run()
