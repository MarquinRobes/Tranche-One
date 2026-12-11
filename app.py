"""Celestia Passage - Tranche 4 (Flask + MySQL/MariaDB).  Run:  flask --app app init-db  &&  flask --app app run"""
from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from flask import Flask, render_template, request, url_for

from config import Config


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)
    app.jinja_env.autoescape = True          # explicit: output escaping is ON for every template

    import security
    security.init_security(app)

    import auth, customer, director, inquiries, services
    app.register_blueprint(customer.main)
    app.register_blueprint(customer.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(director.bp)
    app.register_blueprint(inquiries.bp)

    @app.before_request
    def _expire():
        if request.endpoint and request.endpoint != "static":
            services.expire_overdue()

    # ---- template helpers
    @app.template_filter("peso")
    def peso(value):
        d = Decimal(value or 0)
        return "₱{:,.0f}".format(d) if d == d.to_integral_value() else "₱{:,.2f}".format(d)

    @app.template_filter("dmy")
    def dmy(value):
        return value.strftime("%b %d, %Y") if isinstance(value, (date, datetime)) else ""

    @app.template_filter("dmyhm")
    def dmyhm(value):
        return value.strftime("%b %d, %Y %I:%M %p") if isinstance(value, datetime) else ""

    @app.template_filter("iso")
    def iso(value):
        return value.isoformat() if value else ""

    @app.context_processor
    def _ctx():
        def page_url(n):
            args = request.args.to_dict()
            args["page"] = n
            return url_for(request.endpoint, **{**(request.view_args or {}), **args})
        return {"page_url": page_url, "SERVICE_OPTIONS": inquiries.SERVICE_OPTIONS}

    # ---- errors (generic messages, no stack traces)
    def _err(code, title, msg):
        return render_template("error.html", code=code, title=title, msg=msg), code

    @app.errorhandler(400)
    def e400(e): return _err(400, "Bad request", getattr(e, "description", "") or "The request could not be processed.")

    @app.errorhandler(403)
    def e403(e): return _err(403, "Not allowed", "You do not have permission to view this page.")

    @app.errorhandler(404)
    def e404(e): return _err(404, "Page not found", "We could not find what you were looking for.")

    @app.errorhandler(413)
    def e413(e): return _err(413, "Too large", "That request was too large.")

    @app.errorhandler(500)
    def e500(e): return _err(500, "Something went wrong", "An unexpected error occurred. Please try again.")

    from initdb import register_cli
    register_cli(app)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False)
