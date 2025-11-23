# Hugging Face Connection Error - Solution Summary

## Problem
You're encountering this error:
```
MaxRetryError: Failed to resolve 'huggingface.co'
```

This happens when your application tries to download the `all-MiniLM-L6-v2` sentence-transformers model from Hugging Face.

## What I've Done

### 1. Enhanced the RAG Engine (`backend/app/rag_engine.py`)
- Added local model cache directory support
- Improved error handling for model loading
- Added fallback mechanisms if download fails
- Better error messages with troubleshooting hints

### 2. Created Model Download Script (`backend/download_model.py`)
- Pre-downloads the model to avoid runtime issues
- Includes network connectivity checks
- DNS resolution verification
- Multiple retry strategies
- Multiple cache location attempts
- Detailed error messages and troubleshooting steps

### 3. Created Setup Script (`setup_model.sh`)
- Automated setup process
- Creates virtual environment
- Installs dependencies
- Downloads the model
- Checks network connectivity
- Provides clear success/failure messages

### 4. Created Documentation (`FIX_NETWORK_ERROR.md`)
- Comprehensive troubleshooting guide
- 7 different solution approaches
- Step-by-step instructions
- DNS and network debugging tips
- Manual download instructions

## Quick Fix (Try This First)

```bash
cd /Users/xavier/Documents/github/rag-knowledge-base
chmod +x setup_model.sh
./setup_model.sh
```

This will:
1. Set up your Python environment
2. Install all dependencies
3. Download the model with proper error handling
4. Cache it locally for future use

## If That Doesn't Work

### Option A: Flush DNS Cache (Common Fix)
```bash
sudo dscacheutil -flushcache
sudo killall -HUP mDNSResponder
```

Then retry the setup script.

### Option B: Use Google DNS
```bash
sudo networksetup -setdnsservers Wi-Fi 8.8.8.8 8.8.4.4
```

Then retry the setup script.

### Option C: Manual Steps
```bash
# 1. Navigate to backend
cd /Users/xavier/Documents/github/rag-knowledge-base/backend

# 2. Create/activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Download model
python download_model.py
```

## Understanding the Issue

The error occurs because:
1. **DNS Resolution**: Python's urllib3 sometimes has issues resolving hostnames
2. **First Run**: The model needs to download ~90MB of files on first use
3. **Network Configuration**: Your system might have DNS caching issues
4. **Timing**: The connection might be timing out

## Why This Solution Works

1. **Pre-downloading**: By downloading the model separately, we avoid runtime failures
2. **Local Caching**: Once downloaded, the model is stored locally (no internet needed)
3. **Better Error Handling**: The enhanced code provides clearer error messages
4. **Multiple Strategies**: Tries different cache locations and download methods
5. **Network Verification**: Checks connectivity before attempting download

## What Happens After Fix

Once the model is successfully downloaded:
- ✓ It's cached locally (in `backend/model_cache/` or `~/.cache/`)
- ✓ No internet connection needed for future runs
- ✓ The application will start normally
- ✓ Embeddings will be generated locally

## Verification

To verify the fix worked:
```bash
cd backend
source venv/bin/activate
python -c "from sentence_transformers import SentenceTransformer; m = SentenceTransformer('all-MiniLM-L6-v2'); print('✓ Model loaded successfully')"
```

## Next Steps

1. Run `./setup_model.sh` 
2. If successful, start your application normally
3. If it fails, check `FIX_NETWORK_ERROR.md` for advanced troubleshooting

## Files Modified/Created

- ✓ `backend/app/rag_engine.py` - Enhanced with better error handling
- ✓ `backend/download_model.py` - New download script with retry logic
- ✓ `setup_model.sh` - Automated setup script
- ✓ `FIX_NETWORK_ERROR.md` - Comprehensive troubleshooting guide
- ✓ `NETWORK_ERROR_SOLUTION.md` - This summary document

## Need More Help?

If you're still having issues:
1. Read `FIX_NETWORK_ERROR.md` for detailed troubleshooting
2. Check your firewall/antivirus settings
3. Try a different network (mobile hotspot, different WiFi)
4. Consider manual model download from Hugging Face website

The key is getting that model downloaded once - after that, everything will work offline!
