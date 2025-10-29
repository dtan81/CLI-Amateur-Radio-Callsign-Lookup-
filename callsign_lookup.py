import requests

# ---- USER: FILL THESE IN ----
QRZ_USERNAME = 'user name'
QRZ_PASSWORD = 'password'
# -----------------------------

def get_qrz_session_key(username, password):
    url = f'https://xmldata.qrz.com/xml/current/?username={username};password={password};agent=python-callsign-lookup'
    r = requests.get(url)
    #print("Session key response:\n", r.text)  # For debugging
    if '<Key>' not in r.text:
        raise Exception('Could not get QRZ session key. Check your credentials or XML API access.')
    key = r.text.split('<Key>')[1].split('</Key>')[0]
    return key

def lookup_callsign(callsign, session_key):
    url = f'https://xmldata.qrz.com/xml/current/?s={session_key};callsign={callsign}'
    r = requests.get(url)
    #print("Callsign lookup response:\n", r.text)  # For debugging
    if '<Callsign>' not in r.text:
        print("Callsign not found or error in response.")
        return None

    # Helper to extract XML values safely
    def extract(tag):
        if f"<{tag}>" in r.text:
            return r.text.split(f"<{tag}>")[1].split(f"</{tag}>")[0]
        else:
            return "N/A"

    # Prefer the full formatted name if available
    name = extract('name_fmt')
    if name == "N/A":
        fname = extract('fname')
        lname = extract('name')
        name = f"{fname} {lname}".strip()

    addr = extract('addr1')
    city = extract('addr2')  # QRZ uses addr2 for city!
    state = extract('state')
    country = extract('country')

    return {
        'callsign': callsign,
        'name': name,
        'address': addr,
        'city': city,
        'state': state,
        'country': country
    }

def main():
    import sys
    if len(sys.argv) < 2:
        callsign = input("Enter callsign: ").strip().upper()
    else:
        callsign = sys.argv[1].strip().upper()
    try:
        session_key = get_qrz_session_key(QRZ_USERNAME, QRZ_PASSWORD)
    except Exception as e:
        print(f"Error: {e}")
        return
    result = lookup_callsign(callsign, session_key)
    if result:
        print(f"\nCallsign: {result['callsign']}")
        print(f"Name: {result['name']}")
        print(f"Location: {result['city']}, {result['state']}, {result['country']}")
        print(f"Address: {result['address']}")
    else:
        print("No data found for that callsign.")

if __name__ == '__main__':
    main()
