# Fix: Hugging Face Network Connection Error

## Error Description
You're experiencing a DNS resolution error when the application tries to download the `all-MiniLM-L6-v2` model from Hugging Face:
```
MaxRetryError: Failed to resolve 'huggingface.co'
```

## Root Cause
The `sentence-transformers` library tries to download the embedding model from Hugging Face on first run. This can fail due to:
1. DNS resolution issues in Python's urllib3
2. Network connectivity problems
3. Firewall or proxy restrictions
4. Python-specific network configuration issues

## Solutions (Try in Order)

### Solution 1: Pre-download the Model (Recommended)

1. **Install dependencies first:**
   ```bash
   cd /Users/xavier/Documents/github/rag-knowledge-base/backend
   
   # Create virtual environment if not exists
   python3 -m venv venv
   
   # Activate it
   source venv/bin/activate
   
   # Install requirements
   pip install -r requirements.txt
   ```

2. **Run the download script:**
   ```bash
   python download_model.py
   ```

3. **Restart your application**

### Solution 2: Use Environment Variable for Cache

Set the model cache to use the default HuggingFace cache:

```bash
export SENTENCE_TRANSFORMERS_HOME=~/.cache/sentence_transformers
export HF_HOME=~/.cache/huggingface
```

Add these to your shell profile (`~/.zshrc` or `~/.bashrc`):
```bash
echo 'export SENTENCE_TRANSFORMERS_HOME=~/.cache/sentence_transformers' >> ~/.zshrc
echo 'export HF_HOME=~/.cache/huggingface' >> ~/.zshrc
source ~/.zshrc
```

### Solution 3: Manual Model Download

If automated download fails, manually download the model:

1. **Visit:** https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2

2. **Download these files manually:**
   - `config.json`
   - `modules.json`
   - `pytorch_model.bin`
   - `tokenizer_config.json`
   - `vocab.txt`
   - `special_tokens_map.json`
   - `tokenizer.json`

3. **Create directory structure:**
   ```bash
   mkdir -p ~/.cache/sentence_transformers/sentence-transformers_all-MiniLM-L6-v2
   ```

4. **Move downloaded files to that directory**

### Solution 4: Use Alternative DNS

If DNS resolution is the issue:

1. **Test DNS resolution:**
   ```bash
   nslookup huggingface.co
   ping huggingface.co
   ```

2. **Try using Google DNS:**
   ```bash
   # On macOS
   sudo networksetup -setdnsservers Wi-Fi 8.8.8.8 8.8.4.4
   
   # Or use Cloudflare DNS
   sudo networksetup -setdnsservers Wi-Fi 1.1.1.1 1.0.0.1
   ```

3. **Flush DNS cache:**
   ```bash
   sudo dscacheutil -flushcache
   sudo killall -HUP mDNSResponder
   ```

### Solution 5: Use a Different Model Source

Modify the RAG engine to use a pre-configured offline model or different model source.

### Solution 6: Check for Proxy/VPN Issues

If you're behind a corporate proxy or using a VPN:

1. **Configure pip proxy:**
   ```bash
   export HTTP_PROXY=http://your-proxy:port
   export HTTPS_PROXY=https://your-proxy:port
   ```

2. **Or try disabling VPN temporarily** during model download

### Solution 7: Install Offline Transformers

Use the `transformers` library offline mode:

```bash
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
```

## Testing the Fix

After applying any solution, test with:

```bash
cd /Users/xavier/Documents/github/rag-knowledge-base/backend
source venv/bin/activate
python download_model.py
```

## Quick Start Commands

```bash
# Full setup from scratch
cd /Users/xavier/Documents/github/rag-knowledge-base/backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Download model (with retry)
python download_model.py

# If that fails, try with explicit DNS
export HF_HOME=~/.cache/huggingface
python download_model.py

# Start the backend
cd ..
uvicorn backend.app.main:app --reload
```

## Additional Debugging

If issues persist, check:

1. **Python SSL certificates:**
   ```bash
   python3 -c "import ssl; print(ssl.OPENSSL_VERSION)"
   ```

2. **Network connectivity:**
   ```bash
   curl -I https://huggingface.co
   wget https://huggingface.co
   ```

3. **Python requests library:**
   ```python
   import requests
   response = requests.get("https://huggingface.co")
   print(response.status_code)
   ```

## Still Having Issues?

1. Check firewall settings
2. Try a different network
3. Use mobile hotspot temporarily
4. Contact your network administrator
5. Consider using a pre-packaged model from a USB drive or network share

## Next Steps

Once the model is downloaded successfully, the application should work without network access for future runs (unless you clear the cache).

The model will be cached in:
- `~/.cache/huggingface/` (default)
- `backend/model_cache/` (our custom location)
- `~/.cache/sentence_transformers/` (alternative location)
