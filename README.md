
# IndAcc Demo Memory Backend (Railway-ready)

यह एक छोटा demo FastAPI backend है जो **memory** में data रखता है — meaning restart पर data reset हो जाएगा।
यह खासकर टेस्टिंग और डेमो के लिए है।

## Deploy on Railway (fast)
1. Railway पर लॉगिन/साइन-अप करें: https://railway.app
2. New Project → Deploy from Zip
3. Upload यह ZIP (यहाँ `main.py` और `requirements.txt` होंगे)
4. Railway auto-install करेगा dependencies और सर्वर स्टार्ट करेगा
5. Deploy हो जाने पर आपको Public URL मिलेगा, जैसे: `https://your-app.up.railway.app`
6. उस URL को frontend की `.env` में `VITE_API_URL=` के रूप में डालें

## API Endpoints
- `POST /auth/register`  → JSON: { "email": "", "password": "", "full_name": "" }
- `POST /auth/login`     → form-data: username, password (OAuth2PasswordRequestForm style)
- `GET /portfolio`       → Header: Authorization: Bearer <token>
- `POST /orders`         → Header: Authorization; body: { symbol, side, qty, price }
- `GET /orders`          → Header: Authorization: Bearer <token>

**नोट:** Restart/ redeploy पर सभी डेटा मिट जाएगा — यह डेमो के उद्देश्य से है।
