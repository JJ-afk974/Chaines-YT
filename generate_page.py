import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html import escape
import os
import re


# ============================================================
# CHAÎNES YOUTUBE
# ============================================================

CHANNELS = {
    "France Culture": "UCd5DKToXYTKAQ6khzewww2g",
    "LIMIT": "UCAbFIrKZCYdKucQYnhxWnrA",
    "Green Letter Club": "UC_GM-TPeAx9kKS1CaPwGPow",
    "Chercheur.es": "UCLO7cIpYtzatjO4Sb9mLTQA",

    "Les couilles sur la table": "UCmsEKbOV5Drze1NdtQcsSNg",
    "Dany Caligula": "UCxJka_qnTVquoIL-PQV5POg",
    "Philoxime": "UCdKTlsmvczkdvGjiLinQwmw",

    "2 Hommes en colère": "UCuNMutA469n7rDCEQYp7kcg",
    "Le Tropeur": "UCrpqKTyAxJWSpwmA_BfWTjw",
    "Durendal1": "UCcliHNE38fJ4n4gYYB0TCQw",
    "PafLeMeilleur": "UC1seliweD764wVDgYKLpP9Q",
    
    "EGO": "UCxH16958KSxT4Z9yL_9JYtw",
    "Esquive la Boule de Feu": "UCYPwq5uafGQrr4PW8GQRxew",
    "The Great Review": "UC2ruguOcwnVR2_4DtiGnmLg",
    "ZephRamo": "UCoVUFQORK6E25oBapv7NV9w",

    "Science Etonnante": "UCaNlbnghtwlsGF-KzAFThqA",
    "Science4All": "UC0NCbj8CxzeCGIF6sODJ-7A",
    "Monsieur Phi": "UCqA8H22FwgBVcF3GJpp0MQw",
    "Dwarkesh Patel": "UCXl4i9dYBrFOabk0xGmbkRA",
}

# ============================================================
# CATÉGORIES ET CODE COULEUR
# ============================================================

CHANNEL_CATEGORIES = {
    "France Culture": "Culture",
    "LIMIT": "Culture",
    "Green Letter Club": "Culture",
    "Chercheur.es": "Culture",

    "Les couilles sur la table": "Société",
    "Dany Caligula": "Société",
    "Philoxime": "Société",

    "2 Hommes en colère": "Cinéma",
    "Le Tropeur": "Cinéma",
    "Durendal1": "Cinéma",
    "PafLeMeilleur": "Cinéma",

    "Science Etonnante": "Sciences",
    "Science4All": "Sciences",
    "Monsieur Phi": "Sciences",
    "Dwarkesh Patel": "Sciences",

    "EGO": "Narration",
    "Esquive la Boule de Feu": "Narration",
    "The Great Review": "Narration",
    "ZephRamo": "Narration",
}

CATEGORY_COLORS = {
    "Culture": {
        "accent": "#B8336A",
        "background": "#F8E8EF",
    },
    "Société": {
        "accent": "#726DA8",
        "background": "#EEEDF5",
    },
    "Cinéma": {
        "accent": "#7D8CC4",
        "background": "#ECEFF8",
    },
    "Sciences": {
        "accent": "#A0D2DB",
        "background": "#EAF5F6",
    },
      "Narration": {
        "accent": "#C490D1",
        "background": "#F5ECF7",
    },
}

# ============================================================
# PARAMÈTRES
# ============================================================

DAYS = 14

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

NAMESPACE = {
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "atom": "http://www.w3.org/2005/Atom"
}

date_limite = (
    datetime.now(timezone.utc)
    - timedelta(days=DAYS)
)

# ============================================================
# RÉCUPÉRATION DE LA DURÉE DES VIDÉOS
# ============================================================

YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY")


def get_video_duration(video_id):
    if not YOUTUBE_API_KEY:
        print("Clé API YouTube manquante.")
        return None

    try:
        response = requests.get(
            "https://www.googleapis.com/youtube/v3/videos",
            params={
                "part": "contentDetails",
                "id": video_id,
                "key": YOUTUBE_API_KEY
            },
            timeout=20
        )

        response.raise_for_status()
        items = response.json().get("items", [])

        if not items:
            return None

        duration = items[0]["contentDetails"]["duration"]

        match = re.fullmatch(
            r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?",
            duration
        )

        if not match:
            return None

        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = float(match.group(3) or 0)

        return int(hours * 3600 + minutes * 60 + seconds)

    except Exception as e:
        print(f"Erreur durée {video_id} : {e}")
        return None

def format_duration(seconds):
    if seconds is None:
        return "Durée indisponible"

    minutes, secondes = divmod(int(seconds), 60)
    heures, minutes = divmod(minutes, 60)

    if heures:
        return f"{heures}:{minutes:02d}:{secondes:02d}"

    return f"{minutes}:{secondes:02d}"


# ============================================================
# RÉCUPÉRATION DES VIDÉOS
# ============================================================

videos_by_channel = {}

for channel_name, channel_id in CHANNELS.items():

    videos_by_channel[channel_name] = []

    rss_url = (
        "https://www.youtube.com/feeds/videos.xml"
        f"?channel_id={channel_id}"
    )

    try:
        response = requests.get(
            rss_url,
            headers=HEADERS,
            timeout=20
        )

        if response.status_code != 200:
            print(
                f"❌ {channel_name} : "
                f"HTTP {response.status_code}"
            )
            continue

        root = ET.fromstring(response.text)

    except Exception as e:
        print(
            f"❌ Erreur avec {channel_name} : {e}"
        )
        continue


    # ========================================================
    # PARCOURS DES VIDÉOS
    # ========================================================

    for entry in root.findall(
        "atom:entry",
        NAMESPACE
    ):

        title_element = entry.find(
            "atom:title",
            NAMESPACE
        )

        published_element = entry.find(
            "atom:published",
            NAMESPACE
        )

        video_id_element = entry.find(
            "yt:videoId",
            NAMESPACE
        )

        if (
            title_element is None
            or published_element is None
            or video_id_element is None
        ):
            continue

        title = title_element.text
        published = published_element.text
        video_id = video_id_element.text

        # ----------------------------------------------------
        # DATE
        # ----------------------------------------------------

        date_video = datetime.fromisoformat(
            published.replace("Z", "+00:00")
        )

        # ----------------------------------------------------
        # FILTRE : 14 DERNIERS JOURS
        # ----------------------------------------------------

        if date_video < date_limite:
            continue

        # ----------------------------------------------------
        # FILTRE : 2 # OU PLUS
        # ----------------------------------------------------

        if title.count("#") >= 2:
            continue

        # ----------------------------------------------------
        # FILTRE : VIDÉOS DE MOINS DE 8 MINUTES
        # ----------------------------------------------------

        duration_seconds = get_video_duration(video_id)

        if duration_seconds is not None and duration_seconds < 480:
            continue

        # ----------------------------------------------------
        # AJOUT DE LA VIDÉO
        # ----------------------------------------------------

        videos_by_channel[channel_name].append({
            "id": video_id,
            "title": title,
            "date": date_video,
            "duration": format_duration(duration_seconds),
            "link": (
                "https://www.youtube.com/watch?v="
                + video_id
            )
        })


# ============================================================
# TRI DES VIDÉOS
# ============================================================

for channel_name in videos_by_channel:

    videos_by_channel[channel_name].sort(
        key=lambda video: video["date"],
        reverse=True
    )


# ============================================================
# CONSTRUCTION DES CHAÎNES
# ============================================================

channels_html = ""
total_videos = 0

for channel_name, videos in videos_by_channel.items():

    total_videos += len(videos)

    videos_html = ""

    for video in videos:

        date_formatted = video["date"].strftime(
            "%d/%m/%Y à %H:%M"
        )

        videos_html += (
            '<div class="video">'
            '<label class="watched-label">'
            f'<input type="checkbox" '
            f'class="watched-checkbox" '
            f'data-video-id="{escape(video["id"])}" '
            f'data-published-at="{int(video["date"].timestamp() * 1000)}">'
            '<span>Déjà regardée</span>'
            '</label>'
            f'<div class="video-title">'
            f'{escape(video["title"])}'
            '</div>'
            f'<div class="video-date">'
            f'📅 {date_formatted}'
            '</div>'
            f'<div class="video-duration">'
            f'⏱️ {video["duration"]}'
            '</div>'
            f'<a class="youtube-button" '
            f'href="{escape(video["link"])}" '
            f'target="_blank" '
            f'rel="noopener noreferrer">'
            '▶️ Voir sur YouTube'
            '</a>'
            '</div>'
        )

    nombre = len(videos)

    mot_video = "vidéo" if nombre == 1 else "vidéos"

    category = CHANNEL_CATEGORIES.get(channel_name, "Autres")
    
    category_style = CATEGORY_COLORS.get(
        category,
        {"accent": "#6B7280", "background": "#F3F4F6"}
    )

    # Message si aucune vidéo
    if nombre == 0:
        channel_url = (
            "https://www.youtube.com/channel/"
            + CHANNELS[channel_name]
        )

        videos_html = (
            '<div class="video">'
            '<div class="video-date">'
            'Aucune vidéo publiée durant les 7 derniers jours.'
            '</div>'
            '<a class="youtube-button" '
            f'href="{escape(channel_url)}" '
            'target="_blank" '
            'rel="noopener noreferrer">'
            '📺 Voir la chaîne sur YouTube'
            '</a>'
            '</div>'
        )

    channels_html += (
        '<details class="channel" '
        f'style="--category-color: {category_style["accent"]}; '
        f'--category-background: {category_style["background"]};">'
        '<summary>'
        
        '<div class="channel-top">'
        f'<span class="channel-name">📺 '
        f'{escape(channel_name)}</span>'
        '<span class="notification-dot" hidden '
        'aria-label="Nouvelle vidéo à regarder"></span>'
        '</div>'
        
        '<div class="channel-bottom">'
        f'<span class="category-badge">{escape(category)}</span>'
        f'<span class="video-count">'
        f'{nombre} {mot_video}, dont 0 vues'
        '</span>'
        '</div>'

        '</summary>'
        '<div class="videos">'
        f'{videos_html}'
        '</div>'
        '</details>'
    )

# ============================================================
# AUCUNE VIDÉO
# ============================================================

if not channels_html:

    channels_html = (
        '<div class="empty">'
        'Aucune vidéo trouvée durant les 14 derniers jours.'
        '</div>'
    )


# ============================================================
# TEXTE DU COMPTEUR
# ============================================================

mot_videos = "vidéo" if total_videos == 1 else "vidéos"


# ============================================================
# PAGE HTML
# ============================================================

html = f"""<!DOCTYPE html>
<html lang="fr">

<head>

    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <meta
        name="theme-color"
        content="#111827"
    >

    <title>Mes vidéos YouTube</title>

    <style>

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            background: #f3f4f6;
            color: #111827;
            font-family:
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif;
        }}

        header {{
            background: #111827;
            color: white;
            padding: 25px 18px;
            text-align: center;
        }}

        header h1 {{
            margin: 0 0 7px 0;
            font-size: 25px;
        }}

        header p {{
            margin: 0;
            font-size: 14px;
            opacity: 0.7;
        }}

        main {{
            max-width: 800px;
            margin: auto;
            padding: 15px;
        }}

        .summary {{
            text-align: center;
            color: #6b7280;
            font-size: 14px;
            margin-bottom: 15px;
        }}

        .channel {{
            position: relative;
            background: white;
            border-left: 5px solid var(--category-color, #9ca3af);
            border-radius: 13px;
            margin-bottom: 10px;
            overflow: hidden;
            box-shadow:
                0 2px 7px rgba(0, 0, 0, 0.08);
        }}

       .channel summary {{
           cursor: pointer;
           list-style: none;
           padding: 15px 18px;
           display: flex;
           flex-direction: column;
           align-items: stretch;
           gap: 12px;
           font-weight: 600;
           user-select: none;
        }}
        
        .channel summary::-webkit-details-marker {{
            display: none;
        }}
        
        .channel summary::after {{
            content: "›";
            position: absolute;
            right: 18px;
            top: 13px;
            font-size: 25px;
            color: #9ca3af;
            transition: transform 0.2s;
        }}

        .channel {{
            position: relative;
        }}

        .channel[open] summary::after {{
            transform: rotate(90deg);
        }}

        .channel-top {{
            padding-right: 20px;
        }}

        .channel-name {{
            font-size: 17px;
            line-height: 1.4;
        }}

        .channel-bottom {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
        }}

        .category-badge {{
            display: inline-block;
            padding: 4px 9px;
            border-radius: 999px;
            background: var(--category-background, #F3F4F6);
            color: var(--category-color, #6B7280);
            font-size: 11px;
            font-weight: 700;
            line-height: 1.2;
            white-space: nowrap;
        }}

        .video-count {{
            color: #6b7280;
            font-size: 13px;
            white-space: nowrap;
        }}

        .videos {{
            border-top: 1px solid #e5e7eb;
        }}

        .video {{
            padding: 17px;
            border-bottom: 1px solid #e5e7eb;
        }}

        .video:last-child {{
            border-bottom: none;
        }}

        .video-title {{
            font-size: 16px;
            line-height: 1.45;
            font-weight: 600;
            margin-bottom: 7px;
        }}

        .video-date {{
            color: #6b7280;
            font-size: 13px;
            margin-bottom: 12px;
        }}

        .video-duration {{
            color: #6b7280;
            font-size: 13px;
            margin-bottom: 12px;
        }}


        .youtube-button {{
            display: block;
            background: #dc2626;
            color: white;
            text-decoration: none;
            text-align: center;
            padding: 11px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
        }}

        .youtube-button:active {{
            opacity: 0.8;
        }}

        .empty {{
            background: white;
            border-radius: 13px;
            padding: 30px;
            text-align: center;
            color: #6b7280;
        }}

        .watched-label {{
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 12px;
            color: #6b7280;
            font-size: 13px;
            cursor: pointer;
        }}
        
        .watched-checkbox {{
            width: 18px;
            height: 18px;
            cursor: pointer;
            accent-color: #16a34a;
        }}
        
        .video.watched .video-title {{
            text-decoration: line-through;
            opacity: 0.45;
        }}
        
        .video.watched {{
            background: #f9fafb;
        }}

        .notification-dot {{
            display: inline-block;
            width: 9px;
            height: 9px;
            margin-left: 8px;
            vertical-align: middle;
            border-radius: 50%;
            background: #dc2626;
            box-shadow: 0 0 0 3px rgba(220, 38, 38, 0.12);
        }}
        
        .notification-dot[hidden] {{
            display: none;
        }}

        body.dark-mode .video.watched {{
            background: #17212f;
        }}
        
        /* BOUTON MODE NUIT */
        .theme-toggle {{
            margin-top: 16px;
            padding: 9px 16px;
            border: 1px solid rgba(255,255,255,0.3);
            border-radius: 20px;
            background: rgba(255,255,255,0.12);
            color: white;
            cursor: pointer;
            font-size: 13px;
            font-weight: 600;
        }}
        
        /* MODE NUIT - PAGE */
        body.dark-mode {{
            background-color: #111827 !important;
            color: #f3f4f6 !important;
        }}
        
        /* EN-TÊTE */
        body.dark-mode header {{
            background-color: #030712 !important;
        }}
        
        /* BOÎTES DES CHAÎNES */
        body.dark-mode .channel {{
            background-color: #1f2937 !important;
            border-color: var(--category-color, #6b7280);
        }}
        
        /* TITRES DES CHAÎNES */
        body.dark-mode .channel-name {{
            color: #f9fafb !important;
        }}
        
        /* ZONE DES VIDÉOS */
        body.dark-mode .videos {{
            background-color: #1f2937 !important;
            border-top-color: #374151;
        }}
        
        body.dark-mode .video {{
            background-color: #1f2937 !important;
            border-bottom-color: #374151;
        }}
        
        /* TEXTES */
        body.dark-mode .video-title {{
            color: #f3f4f6 !important;
        }}
        
        body.dark-mode .video-date,
        body.dark-mode .video-duration,
        body.dark-mode .video-count,
        body.dark-mode .watched-label,
        
        body.dark-mode .summary {{
            color: #9ca3af !important;
        }}
        
        /* VIDÉOS REGARDÉES */
        body.dark-mode .video.watched {{
            background-color: #17212f !important;
        }}
        
        /* MESSAGE AUCUNE VIDÉO */
        body.dark-mode .empty {{
            background-color: #1f2937 !important;
            color: #9ca3af !important;
        }}
        
        /* BADGES CATÉGORIES */
        body.dark-mode .category-badge {{
            filter: brightness(0.85);
        }}

        .video .youtube-button {{
            margin-top: 12px;
        }}
        
    </style>

</head>
                
<body>

<header>

    <h1>YouTube</h1>

    <p>Vidéos publiées durant les 14 derniers jours</p>

    <button id="theme-toggle" class="theme-toggle">
        🌙 Mode nuit
    </button>

</header>

<main>

    <div class="summary">
        {total_videos} {mot_videos} trouvée(s)
    </div>

    {channels_html}

</main>

<script>

document.addEventListener("DOMContentLoaded", function() {{

    const STORAGE_KEY = "youtube_videos_watched";
    
    // =================================
    // GESTION DU MODE NUIT
    // =================================
    
    const THEME_KEY = "youtube_theme";
    const themeButton = document.getElementById("theme-toggle");
    let darkMode = localStorage.getItem(THEME_KEY) === "dark";
    
    function updateTheme() {{
        if (darkMode) {{
            document.body.classList.add("dark-mode");
            themeButton.textContent = "☀️ Mode jour";
        }} else {{
            document.body.classList.remove("dark-mode");
            themeButton.textContent = "🌙 Mode nuit";
        }}
    }}
    updateTheme();
    themeButton.addEventListener("click", function() {{
        darkMode = !darkMode;
        localStorage.setItem(
            THEME_KEY,
            darkMode ? "dark" : "light"
        );
        updateTheme();
    }});

    let watchedVideos = JSON.parse(
        localStorage.getItem(STORAGE_KEY) || "[]"
    );

    function updateChannelCount(channelElement) {{
        const checkboxes = channelElement.querySelectorAll(
            ".watched-checkbox"
        );
            
        const total = checkboxes.length;
            
        const watched = channelElement.querySelectorAll(
            ".watched-checkbox:checked"
        ).length;
            
        const videoWord = total === 1 ? "vidéo" : "vidéos";
        const watchedWord = watched === 1 ? "vue" : "vues";
            
        const counter = channelElement.querySelector(".video-count");
            
        if (counter) {{
            counter.textContent =
            total + " " + videoWord +
            ", dont " + watched + " " + watchedWord;
        }}
    }}

    function updateChannelNotification(channelElement) {{
        const cutoff = Date.now() - 12 * 60 * 60 * 1000;
        const hasNewUnwatchedVideo = Array.from(
            channelElement.querySelectorAll(".watched-checkbox")
            ).some(function(checkbox) {{
                const publishedAt = Number(
                checkbox.dataset.publishedAt
                );
                return !checkbox.checked &&
                    publishedAt >= cutoff &&
                    publishedAt <= Date.now();
            }}
        );
        const notificationDot = channelElement.querySelector(
            ".notification-dot"
        );
        if (notificationDot) {{
            notificationDot.hidden = !hasNewUnwatchedVideo;
        }}
    }}

    const checkboxes = document.querySelectorAll(
        ".watched-checkbox"
    );

    checkboxes.forEach(function(checkbox) {{

        const videoId = checkbox.dataset.videoId;
        const videoElement = checkbox.closest(".video");

        // Restaurer l'état enregistré
        checkbox.checked = watchedVideos.includes(videoId);

        if (checkbox.checked) {{
            videoElement.classList.add("watched");
        }}

        // Sauvegarder chaque modification
        checkbox.addEventListener("change", function() {{

            if (checkbox.checked) {{

                if (!watchedVideos.includes(videoId)) {{
                    watchedVideos.push(videoId);
                }}

                videoElement.classList.add("watched");

            }} else {{

                watchedVideos = watchedVideos.filter(
                    id => id !== videoId
                );

                videoElement.classList.remove("watched");
            }}

            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(watchedVideos)
            );
            const channelElement = videoElement.closest(".channel");
            updateChannelCount(channelElement);
            updateChannelNotification(channelElement);

        }});

    }});

    document.querySelectorAll(".channel").forEach(function(channelElement) {{
        updateChannelCount(channelElement);
        updateChannelNotification(channelElement);
    }});

}});

</script>

</body>

</html>
"""


# ============================================================
# CRÉATION DE INDEX.HTML
# ============================================================

with open(
    "index.html",
    "w",
    encoding="utf-8"
) as file:

    file.write(html)


print(
    f"✅ Page créée avec "
    f"{total_videos} vidéo(s)"
)
