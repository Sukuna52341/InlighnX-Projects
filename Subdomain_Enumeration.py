import requests
import threading
import sys
import os

def check_subdomain(subdomain, domain, lock, output_file):
    # Try HTTPS first, then HTTP
    for protocol in ['https', 'http']:
        url = f"{protocol}://{subdomain}.{domain}"
        try:
            response = requests.get(url, timeout=5)
            # Consider it active if no connection error (even if 404, it's reachable)
            with lock:
                output_file.write(f"{subdomain}.{domain}\n")
                print(f"Found active subdomain: {subdomain}.{domain}")
            break  # If one works, don't try the other
        except requests.exceptions.RequestException:
            # Connection error, try next protocol
            continue

def main():
    if len(sys.argv) != 2:
        print("Usage: python Subdomain_Enumeration.py <domain>")
        sys.exit(1)

    domain = sys.argv[1]

    if not os.path.exists('subdomains.txt'):
        print("Error: subdomains.txt file not found. Please create it with a list of potential subdomains.")
        sys.exit(1)

    with open('subdomains.txt', 'r') as f:
        subdomains = [line.strip() for line in f if line.strip()]

    with open('discovered_subdomains.txt', 'w') as output_file:
        lock = threading.Lock()
        threads = []

        for subdomain in subdomains:
            thread = threading.Thread(target=check_subdomain, args=(subdomain, domain, lock, output_file))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

    print("Subdomain enumeration completed. Results saved to discovered_subdomains.txt")

if __name__ == "__main__":
    main()