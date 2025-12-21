import requests

# Apple App Store RSS feed (这是公开的API)
app_id = "389801252"
country = "us"
page = 1

# Apple的官方RSS endpoint
url = f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"

print(f"Testing URL: {url}")

response = requests.get(url)
print(f"Status Code: {response.status_code}")
print(f"Response length: {len(response.text)}")
print(f"First 500 chars: {response.text[:500]}")

if response.status_code == 200:
    try:
        data = response.json()
        print("\n✓ Valid JSON!")
        print(f"Keys: {data.keys()}")
    except:
        print("\n✗ Invalid JSON")
        print(f"Full response: {response.text}")