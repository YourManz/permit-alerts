import logging

import stripe
from fastapi import FastAPI, Header, HTTPException, Request, Response

from permit_alerts.billing import handle_stripe_event
from permit_alerts.paths import stripe_secret_key, stripe_webhook_secret

log = logging.getLogger(__name__)
app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/stripe/webhook")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None)):
    payload = await request.body()
    secret = stripe_webhook_secret()

    if secret:
        try:
            event = stripe.Webhook.construct_event(payload, stripe_signature, secret)
        except stripe.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")
    else:
        import json
        log.warning("STRIPE_WEBHOOK_SECRET not set — skipping signature verification")
        event = json.loads(payload)

    result = handle_stripe_event(event)
    return {"result": result}
