import socket
import concurrent.futures
import argparse
import sys

def scan_port(ip, port, timeout=1):
    """
    Scan a single port on the target IP.
    Returns (port, is_open, banner)
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        if result == 0:
            # Port is open, try to get banner
            banner = get_banner(sock)
            sock.close()
            return port, True, banner
        else:
            sock.close()
            return port, False, ""
    except Exception as e:
        return port, False, ""

def get_banner(sock):
    """
    Attempt to grab a banner from the open socket.
    Sends a basic HTTP request or tries to receive data.
    """
    try:
        # Try HTTP banner first
        sock.send(b"HEAD / HTTP/1.0\r\n\r\n")
        banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
        if banner:
            return banner.split('\n')[0]  # First line
    except:
        pass

    try:
        # Fallback: just receive whatever is sent
        banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
        if banner:
            return banner[:50] + "..." if len(banner) > 50 else banner
    except:
        pass

    return "No banner available"

def main():
    parser = argparse.ArgumentParser(description='Multi-threaded Port Scanner')
    parser.add_argument('ip', help='Target IP address')
    parser.add_argument('start_port', type=int, help='Starting port number')
    parser.add_argument('end_port', type=int, help='Ending port number')
    parser.add_argument('--timeout', type=float, default=1.0, help='Connection timeout in seconds (default: 1.0)')
    parser.add_argument('--max_workers', type=int, default=100, help='Maximum number of threads (default: 100)')

    args = parser.parse_args()

    if args.start_port < 1 or args.end_port > 65535 or args.start_port > args.end_port:
        print("Error: Invalid port range. Ports must be between 1 and 65535, and start <= end.")
        sys.exit(1)

    print(f"Scanning {args.ip} from port {args.start_port} to {args.end_port}...")
    print(f"Using {args.max_workers} threads with {args.timeout}s timeout.\n")

    open_ports = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        # Submit all port scans
        futures = [executor.submit(scan_port, args.ip, port, args.timeout) for port in range(args.start_port, args.end_port + 1)]

        # Collect results as they complete
        for future in concurrent.futures.as_completed(futures):
            port, is_open, banner = future.result()
            if is_open:
                open_ports.append((port, banner))

    # Display results
    if open_ports:
        print("Open Ports Found:")
        print("-" * 60)
        print(f"{'Port':<10} {'Banner/Service'}")
        print("-" * 60)
        for port, banner in sorted(open_ports):
            print(f"{port:<10} {banner}")
    else:
        print("No open ports found in the specified range.")

    print(f"\nScan completed. Total open ports: {len(open_ports)}")

if __name__ == "__main__":
    main()
