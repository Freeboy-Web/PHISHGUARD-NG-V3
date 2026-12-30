
from django.shortcuts import render, redirect
from django.db.models import Q

from .ml.predict import predict_email, predict_url
from .models import ScanHistory


# ===========================
# HOME
# ===========================

def home(request):
    total_threats = ScanHistory.objects.filter(
        prediction__icontains="phishing"
    ).count()

    total_emails = ScanHistory.objects.filter(
        scan_type="Email"
    ).count()

    total_urls = ScanHistory.objects.filter(
        scan_type="URL"
    ).count()

    recent_scans = ScanHistory.objects.all().order_by(
        "-created_at"
    )[:5]

    context = {
        "total_threats": total_threats,
        "total_emails": total_emails,
        "total_urls": total_urls,
        "recent_scans": recent_scans,
    }

    return render(request, "detector/home.html", context)


# ===========================
# MODEL COMPARISON
# ===========================

def model_comparison(request):
    context = {
        "email_models": [
            {
                "name": "Logistic Regression",
                "accuracy": "99.35%"
            },
            {
                "name": "Random Forest",
                "accuracy": "99.25%"
            },
            {
                "name": "Naive Bayes",
                "accuracy": "99.17%"
            },
        ],

        "url_models": [
            {
                "name": "Random Forest",
                "accuracy": "91.57%"
            },
            {
                "name": "Logistic Regression",
                "accuracy": "86.35%"
            },
            {
                "name": "Naive Bayes",
                "accuracy": "83.33%"
            },
        ],
    }

    return render(
        request,
        "detector/model_comparison.html",
        context
    )


# ===========================
# EMAIL SCANNER
# ===========================

def email_scanner(request):
    result = None
    confidence = None
    email_text = ""
    risk = None
    recommendation = None
    model = "Logistic Regression"
    model_results = None

    if request.method == "POST":
        subject = request.POST.get("subject", "")
        body = request.POST.get("body", "")

        try:
            email_results = predict_email(subject, body)

            result_data = email_results["Logistic Regression"]
            prediction = result_data["prediction"]
            confidence = result_data["confidence"]

            if prediction == "Phishing Email":
                result = "Phishing Email"
                risk = "High"
                recommendation = (
                    "Do not click any links or download attachments. "
                    "Verify the sender before responding."
                )
            else:
                result = "Legitimate Email"
                risk = "Low"
                recommendation = (
                    "This email was classified as legitimate by the model. "
                    "Remain cautious with links and attachments."
                )

            email_text = body
            model_results = email_results

            ScanHistory.objects.create(
                scan_type="Email",
                input_data=email_text,
                prediction=result,
                confidence=confidence
            )

        except (ValueError, TypeError) as error:
            recommendation = str(error)

    return render(
        request,
        "detector/email_scanner.html",
        {
            "result": result,
            "confidence": confidence,
            "email_text": email_text,
            "risk": risk,
            "recommendation": recommendation,
            "model": model,
            "model_results": model_results,
        }
    )


# ===========================
# URL SCANNER
# ===========================

def url_scanner(request):
    result = None
    confidence = None
    url = ""
    risk = None
    recommendation = None
    model = "Random Forest"

    if request.method == "POST":
        url = request.POST.get("url", "").strip()

        try:
            prediction, confidence = predict_url(url)

            print("URL MODEL OUTPUT:", prediction)
            print("CONFIDENCE:", confidence)

            # According to the Kaggle dataset description:
            # 0 = Phishing URL
            # 1 = Legitimate URL
            if int(prediction) == 0:
                result = "Phishing URL"
                risk = "High"
                recommendation = (
                    "The model classified this URL as potentially "
                    "phishing. Avoid entering passwords, personal "
                    "information, or payment details."
                )
            elif int(prediction) == 1:
                result = "Legitimate URL"
                risk = "Low"
                recommendation = (
                    "The model classified this URL as legitimate. "
                    "This is not a guarantee of safety; verify the "
                    "website before sharing sensitive information."
                )
            else:
                raise ValueError("The model returned an unknown class.")

            ScanHistory.objects.create(
                scan_type="URL",
                input_data=url,
                prediction=result,
                confidence=confidence
            )

        except (ValueError, TypeError) as error:
            result = None
            confidence = None
            risk = None
            recommendation = str(error)

    return render(
        request,
        "detector/url_scanner.html",
        {
            "result": result,
            "confidence": confidence,
            "url": url,
            "risk": risk,
            "recommendation": recommendation,
            "model": model,
        }
    )


# ===========================
# CLEAR HISTORY
# ===========================

def clear_history(request):
    ScanHistory.objects.all().delete()
    return redirect("history")


# ===========================
# SCAN HISTORY
# ===========================

def history(request):
    scans = ScanHistory.objects.order_by("-created_at")

    context = {
        "scans": scans,
        "total_scans": ScanHistory.objects.count(),

        "phishing_scans": ScanHistory.objects.filter(
            prediction__icontains="phishing"
        ).count(),

        "safe_scans": ScanHistory.objects.exclude(
            prediction__icontains="phishing"
        ).count(),

        "email_scans": ScanHistory.objects.filter(
            scan_type="Email"
        ).count(),

        "url_scans": ScanHistory.objects.filter(
            scan_type="URL"
        ).count(),
    }

    return render(
        request,
        "detector/history.html",
        context
    )
