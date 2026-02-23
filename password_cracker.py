import hashlib
import itertools
import threading
import queue
import argparse
import sys

def hash_password(password, hash_type):
    if hash_type == 'md5':
        return hashlib.md5(password.encode()).hexdigest()
    elif hash_type == 'sha1':
        return hashlib.sha1(password.encode()).hexdigest()
    elif hash_type == 'sha256':
        return hashlib.sha256(password.encode()).hexdigest()
    else:
        raise ValueError(f"Unsupported hash type: {hash_type}")

def dictionary_attack(target_hash, hash_type, wordlist, num_threads=4):
    found = [None]
    lock = threading.Lock()

    def check_chunk(words):
        for word in words:
            word = word.strip()
            if not word:
                continue
            if found[0]:
                return
            h = hash_password(word, hash_type)
            if h == target_hash:
                with lock:
                    if not found[0]:
                        found[0] = word
                return

    try:
        with open(wordlist, 'r', encoding='utf-8', errors='ignore') as f:
            words = f.readlines()
    except FileNotFoundError:
        print(f"Wordlist file not found: {wordlist}")
        return None

    if not words:
        print("Wordlist is empty")
        return None

    chunk_size = max(1, len(words) // num_threads)
    threads = []
    for i in range(num_threads):
        start = i * chunk_size
        end = (i + 1) * chunk_size if i < num_threads - 1 else len(words)
        chunk = words[start:end]
        t = threading.Thread(target=check_chunk, args=(chunk,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    return found[0]

def brute_force_attack(target_hash, hash_type, min_length, max_length, charset, num_threads=4):
    if max_length > 8:
        print("Warning: max_length > 8 may take an extremely long time and consume a lot of memory. Consider reducing it.")
        return None

    found = [None]
    lock = threading.Lock()
    q = queue.Queue(maxsize=10000)  # Limit queue size to prevent memory issues

    def producer():
        try:
            for length in range(min_length, max_length + 1):
                for combo in itertools.product(charset, repeat=length):
                    if found[0]:
                        return
                    password = ''.join(combo)
                    q.put(password)
            # Signal end
            for _ in range(num_threads):
                q.put(None)
        except KeyboardInterrupt:
            pass

    def consumer():
        while True:
            try:
                password = q.get(timeout=1)
                if password is None:
                    break
                if found[0]:
                    continue
                h = hash_password(password, hash_type)
                if h == target_hash:
                    with lock:
                        if not found[0]:
                            found[0] = password
                    break
            except queue.Empty:
                continue

    producer_thread = threading.Thread(target=producer, daemon=True)
    producer_thread.start()

    consumer_threads = []
    for _ in range(num_threads):
        t = threading.Thread(target=consumer, daemon=True)
        t.start()
        consumer_threads.append(t)

    producer_thread.join()
    for t in consumer_threads:
        t.join()

    return found[0]

def main():
    parser = argparse.ArgumentParser(description='Password Cracker using Dictionary or Brute Force Attack')
    parser.add_argument('hash', help='Target hash to crack')
    parser.add_argument('hash_type', choices=['md5', 'sha1', 'sha256'], help='Hash algorithm type')
    parser.add_argument('--wordlist', help='Path to wordlist file for dictionary attack')
    parser.add_argument('--min_length', type=int, default=1, help='Minimum password length for brute force (default: 1)')
    parser.add_argument('--max_length', type=int, default=4, help='Maximum password length for brute force (default: 4)')
    parser.add_argument('--charset', default='abcdefghijklmnopqrstuvwxyz0123456789', help='Charset for brute force (default: lowercase + digits)')

    args = parser.parse_args()

    if args.wordlist:
        print("Starting dictionary attack...")
        result = dictionary_attack(args.hash, args.hash_type, args.wordlist)
    else:
        print("Starting brute force attack...")
        result = brute_force_attack(args.hash, args.hash_type, args.min_length, args.max_length, args.charset)

    if result:
        print(f"Password found: {result}")
    else:
        print("Password not found")

if __name__ == "__main__":
    main()
