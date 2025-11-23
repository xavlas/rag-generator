"""
Script to pre-download the sentence-transformers model
This helps avoid network issues during runtime
"""
import os
import sys
import time
import socket
from typing import Optional

def check_connectivity() -> bool:
    """Check if we can reach huggingface.co"""
    print("Checking network connectivity to huggingface.co...")
    try:
        socket.create_connection(("huggingface.co", 443), timeout=5)
        print("✓ Network connection to huggingface.co successful")
        return True
    except (socket.timeout, socket.error) as e:
        print(f"❌ Cannot reach huggingface.co: {e}")
        return False

def check_dns() -> bool:
    """Check DNS resolution"""
    print("Checking DNS resolution...")
    try:
        ip = socket.gethostbyname("huggingface.co")
        print(f"✓ DNS resolved huggingface.co to {ip}")
        return True
    except socket.gaierror as e:
        print(f"❌ DNS resolution failed: {e}")
        return False

def download_model_with_retry(max_retries: int = 3) -> bool:
    """Download the embedding model to local cache with retry logic"""
    model_name = "all-MiniLM-L6-v2"
    
    print(f"\n{'='*60}")
    print(f"Downloading model: {model_name}")
    print("This may take a few minutes on first run...")
    print(f"{'='*60}\n")
    
    # Check network first
    if not check_dns():
        print("\n⚠ DNS resolution issue detected")
        print("Try these fixes:")
        print("  1. sudo dscacheutil -flushcache")
        print("  2. sudo killall -HUP mDNSResponder")
        print("  3. sudo networksetup -setdnsservers Wi-Fi 8.8.8.8 8.8.4.4")
        return False
    
    if not check_connectivity():
        print("\n⚠ Network connectivity issue detected")
        print("Please check your internet connection and firewall settings")
        return False
    
    # Try importing after network checks
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("❌ sentence-transformers not installed!")
        print("Run: pip install sentence-transformers")
        return False
    
    # Try multiple cache strategies
    cache_strategies = [
        ("Local cache", os.path.join(os.path.dirname(__file__), "model_cache")),
        ("Home cache", os.path.expanduser("~/.cache/sentence_transformers")),
        ("Default", None)  # Let sentence-transformers decide
    ]
    
    for attempt in range(max_retries):
        for strategy_name, cache_dir in cache_strategies:
            try:
                print(f"\nAttempt {attempt + 1}/{max_retries} - Using {strategy_name}")
                
                if cache_dir:
                    os.makedirs(cache_dir, exist_ok=True)
                    print(f"Cache directory: {cache_dir}")
                    model = SentenceTransformer(model_name, cache_folder=cache_dir)
                else:
                    model = SentenceTransformer(model_name)
                
                print(f"✓ Model downloaded successfully!")
                
                # Test the model
                test_embedding = model.encode("Test sentence", show_progress_bar=False)
                print(f"✓ Model test successful! Embedding dimension: {len(test_embedding)}")
                
                if cache_dir:
                    print(f"✓ Model cached at: {cache_dir}")
                
                print("\n" + "="*60)
                print("SUCCESS! Model is ready to use.")
                print("="*60)
                return True
                
            except Exception as e:
                print(f"⚠ {strategy_name} failed: {str(e)}")
                if "Max retries exceeded" in str(e) or "Failed to resolve" in str(e):
                    print("  → Network/DNS issue detected")
                continue
        
        if attempt < max_retries - 1:
            wait_time = (attempt + 1) * 2
            print(f"\nWaiting {wait_time} seconds before retry...")
            time.sleep(wait_time)
    
    # All attempts failed
    print("\n" + "="*60)
    print("❌ All download attempts failed")
    print("="*60)
    print("\nTroubleshooting Steps:")
    print("1. Check internet connection: ping huggingface.co")
    print("2. Try with different DNS:")
    print("   sudo networksetup -setdnsservers Wi-Fi 8.8.8.8 8.8.4.4")
    print("3. Flush DNS cache:")
    print("   sudo dscacheutil -flushcache")
    print("   sudo killall -HUP mDNSResponder")
    print("4. Test in browser: https://huggingface.co")
    print("5. Try with VPN or different network")
    print("6. Check firewall/antivirus settings")
    print("\nFor offline installation, see: FIX_NETWORK_ERROR.md")
    
    return False

def main():
    """Main function"""
    print("\n" + "="*60)
    print("Sentence Transformers Model Download Script")
    print("="*60)
    
    success = download_model_with_retry(max_retries=3)
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
