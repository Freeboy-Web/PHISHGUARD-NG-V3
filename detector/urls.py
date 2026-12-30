from django.urls import path
from . import views


urlpatterns = [

    path(
        "",
        views.home,
        name="home"
    ),


    path(
        "email/",
        views.email_scanner,
        name="email_scanner"
    ),


    path(
        "url/",
        views.url_scanner,
        name="url_scanner"
    ),


    path(
        "comparison/",
        views.model_comparison,
        name="model_comparison"
    ),


    path(
        "history/",
        views.history,
        name="history"
    ),
    path(
    "history/clear/",
    views.clear_history,
    name="clear_history"
),

]
