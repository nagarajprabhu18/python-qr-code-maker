
from flask import Flask, render_template, request, send_file
import qrcode
from io import BytesIO
import re

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    qr_image = None
    error = None

    if request.method == "POST":
        data = request.form.get("data", "").strip()
        fill_color = request.form.get("fill_color", "#000000")
        back_color = request.form.get("back_color", "#ffffff")

        if not data:
            error = "Please enter text or a URL."
        elif len(data) > 2000:
            error = "Input is too long. Maximum 2000 characters."
        elif not re.fullmatch(r"#[0-9a-fA-F]{6}", fill_color):
            error = "Invalid foreground color."
        elif not re.fullmatch(r"#[0-9a-fA-F]{6}", back_color):
            error = "Invalid background color."
        else:
            qr = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=10,
                border=4
            )

            qr.add_data(data)
            qr.make(fit=True)

            img = qr.make_image(
                fill_color=fill_color,
                back_color=back_color
            ).convert("RGB")

            buffer = BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)

            qr_image = True

            # Store generated image temporarily
            app.config["QR_IMAGE"] = buffer.getvalue()

    return render_template(
        "index.html",
        qr_image=qr_image,
        error=error
    )


@app.route("/download")
def download():
    image_data = app.config.get("QR_IMAGE")

    if not image_data:
        return "Generate a QR code first.", 404

    buffer = BytesIO(image_data)
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="image/png",
        as_attachment=True,
        download_name="my_qrcode.png"
    )


if __name__ == "__main__":
    app.run(debug=True)
