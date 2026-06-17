from flask import Flask, request, jsonify, send_file
import yt_dlp
import os
import uuid

app = Flask(__name__)

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "ok", "message": "Service d'extraction actif"})


@app.route("/extract", methods=["POST"])
def extract():
    data = request.get_json()
    if not data or "url" not in data:
        return jsonify({"error": "Merci de fournir un champ 'url' dans le corps JSON"}), 400

    video_url = data["url"]
    file_id = str(uuid.uuid4())
    output_path = os.path.join(DOWNLOAD_DIR, f"{file_id}.mp4")

    ydl_opts = {
        "outtmpl": output_path,
        "format": "mp4/best",
        "quiet": True,
        "no_warnings": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
    except Exception as e:
        return jsonify({"error": f"Échec de l'extraction: {str(e)}"}), 500

    kpi = {
        "vues": info.get("view_count"),
        "likes": info.get("like_count"),
        "commentaires": info.get("comment_count"),
        "partages": info.get("repost_count"),
        "description": info.get("description"),
        "auteur": info.get("uploader"),
        "plateforme": info.get("extractor"),
        "duree_secondes": info.get("duration"),
        "hashtags": info.get("tags") or [],
        "titre": info.get("title"),
    }

    return jsonify({
        "fichier_video": output_path,
        "file_id": file_id,
        "kpi": kpi,
    })


@app.route("/download/<file_id>", methods=["GET"])
def download(file_id):
    file_path = os.path.join(DOWNLOAD_DIR, f"{file_id}.mp4")
    if not os.path.exists(file_path):
        return jsonify({"error": "Fichier introuvable. Il a peut-être expiré (service redémarré)."}), 404
    return send_file(file_path, mimetype="video/mp4")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
