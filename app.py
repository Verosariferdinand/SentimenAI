# app.py - Flask Backend untuk SentimenAI
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file
import sqlite3
import re
from datetime import datetime
from textblob import TextBlob
import os
import csv
import io 
from werkzeug.utils import secure_filename 


app = Flask(__name__)
app.config['SECRET_KEY'] = 'siapakaudatangkemari44-98-49-484-9'
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
TEXT_COLUMNS = {"text", "teks", "komentar", "comment", "review", "ulasan", "message", "pesan"}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS




# Database setup
def init_db():
    conn = sqlite3.connect('sentiment.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            sentiment TEXT NOT NULL,
            polarity REAL NOT NULL,
            confidence REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Enhanced Indonesian sentiment analysis
class IndonesianSentimentAnalyzer:
    def __init__(self):
        # Normalisasi kata slang → baku
        self.normalization_dict = {
            'gk': 'tidak',
            'ga': 'tidak',
            'nggak': 'tidak',
            'ngga': 'tidak',
            'tdk': 'tidak',
            'bgt': 'banget',
            'bngt': 'banget',
            'sgt': 'sangat',
            'anjir': 'anjing',
            'anjirr': 'anjing',
            'anjay': 'anjing',
            'asu': 'anjing',
            'kampret': 'anjing',
            'goblokkk': 'goblok',
            'tololl': 'tolol',
            'bt': 'badmood',
            'kw': 'palsu',
            'mantul': 'mantap',
            'kereenn': 'keren',
            'jancok': 'anjing'
        }

        # Kata positif
        self.positive_words = [
            'bagus','baik','enak','suka','senang','puas','mantap','keren',
            'hebat','luar biasa','amazing','sempurna','terbaik','recommended',
            'memuaskan','berkualitas','elegan','indah','cantik','gokil',
            'top','oke','juara','istimewa','fantastic','wonderful','excellent',
            'love','like','enjoy','happy','great','good','nice','awesome',
            'brilliant','outstanding','perfect','superb','incredible',
            'remarkable','impressive','delicious','tasty','fresh','mantul',
            'kereen','solid','ramah','fast','murah','worth','bersih','rapi',
            'nyaman','topmarkotop','asik','menarik','recommended','legit'
        ]

        # Kata negatif (termasuk slang / kasar)
        self.negative_words = [
            'buruk','jelek','tidak enak','lambat','kecewa','mahal','rusak',
            'payah','mengecewakan','terrible','bad','worst','hate','dislike',
            'slow','expensive','broken','awful','horrible','disgusting',
            'annoying','frustrated','angry','sad','disappointed','poor',
            'cheap','boring','ugly','rude','unprofessional','overpriced',
            'tasteless','stale','dirty','noisy','crowded','unfriendly',

            # slang / kasar tambahan
            'anjing','anjir','anjirr','anjay','asu','goblok','tolol','bego',
            'kampret','bangsat','tai','kontol','memek','jancok','idiot',
            'brengsek','cacat','sialan','parah','lebay','alay','fak','fuck',
            'shit','stupid','dumb','loser','ngehe','tololll','gila'
        ]

        # Kata penguat (intensifier)
        self.intensifiers = {
            'sangat': 2.0, 'banget': 2.0, 'sekali': 1.8, 'amat': 2.0,
            'parah': 2.0, 'abis': 2.0, 'pol': 2.2,
            'bgt': 2.0, 'really': 1.8, 'extremely': 2.5, 'super': 2.0,
            'terlalu': 2.0, 'lebih': 1.5
        }

        # Kata negasi
        self.negations = ['tidak','bukan','belum','jangan','never','no','not','ga','gk','nggak']

    def normalize_text(self, text):
        words = text.lower().split()
        return " ".join([self.normalization_dict.get(w, w) for w in words])

    def preprocess_text(self, text):
        # Normalisasi slang → baku
        text = self.normalize_text(text)
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        return text.split()

    def analyze_sentiment(self, text):
        words = self.preprocess_text(text)
        sentiment_score, word_count = 0, len(words)
        positive_count, negative_count = 0, 0

        i = 0
        while i < len(words):
            word = words[i]

            negation_multiplier = -1 if i > 0 and words[i-1] in self.negations else 1
            intensity_multiplier = self.intensifiers.get(words[i-1], 1) if i > 0 else 1

            if any(pos in word for pos in self.positive_words):
                sentiment_score += 1 * intensity_multiplier * negation_multiplier
                positive_count += 1
            elif any(neg in word for neg in self.negative_words):
                sentiment_score += -1 * intensity_multiplier * negation_multiplier
                negative_count += 1
            i += 1

        blob = TextBlob(text)
        textblob_polarity = blob.sentiment.polarity

        lexicon_polarity = sentiment_score / word_count if word_count > 0 else 0
        final_polarity = (0.7 * lexicon_polarity) + (0.3 * textblob_polarity)

        if final_polarity > 0.1:
            sentiment = 'Positif'
        elif final_polarity < -0.1:
            sentiment = 'Negatif'
        else:
            sentiment = 'Netral'

        confidence = min(abs(final_polarity) * 100 + 60, 95)

        return {
            'sentiment': sentiment,
            'polarity': round(final_polarity, 3),
            'confidence': round(confidence, 1),
            'positive_words': positive_count,
            'negative_words': negative_count,
            'total_words': word_count
        }

# Initialize sentiment analyzer
analyzer = IndonesianSentimentAnalyzer()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        text = data.get('text', '').strip()

        if not text:
            return jsonify({'error': 'Text tidak boleh kosong'}), 400

        if len(text) > 1000:
            return jsonify({'error': 'Text terlalu panjang (maksimal 1000 karakter)'}), 400

        # Analyze sentiment
        result = analyzer.analyze_sentiment(text)

        # Save to database
        conn = sqlite3.connect('sentiment.db')
        c = conn.cursor()
        c.execute('''
            INSERT INTO analyses (text, sentiment, polarity, confidence)
            VALUES (?, ?, ?, ?)
        ''', (text[:200], result['sentiment'], result['polarity'], result['confidence']))
        conn.commit()
        conn.close()

        # Add timestamp
        result['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        result['text'] = text[:100] + ('...' if len(text) > 100 else '')

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': f'Error dalam analisis: {str(e)}'}), 500

@app.route('/history')
def get_history():
    try:
        conn = sqlite3.connect('sentiment.db')
        c = conn.cursor()
        c.execute('''
            SELECT text, sentiment, polarity, confidence, timestamp 
            FROM analyses 
            ORDER BY timestamp DESC 
            LIMIT 10
        ''')

        results = c.fetchall()
        conn.close()

        history = []
        for row in results:
            history.append({
                'text': row[0],
                'sentiment': row[1],
                'polarity': row[2],
                'confidence': row[3],
                'timestamp': row[4]
            })

        return jsonify(history)

    except Exception as e:
        return jsonify({'error': f'Error mengambil history: {str(e)}'}), 500

@app.route('/clear-history', methods=['POST'])
def clear_history():
    try:
        conn = sqlite3.connect('sentiment.db')
        c = conn.cursor()
        c.execute('DELETE FROM analyses')
        conn.commit()
        conn.close()

        return jsonify({'message': 'History berhasil dihapus'})

    except Exception as e:
        return jsonify({'error': f'Error menghapus history: {str(e)}'}), 500

@app.route('/stats')
def get_stats():
    try:
        conn = sqlite3.connect('sentiment.db')
        c = conn.cursor()

        # Get statistics
        c.execute('''
            SELECT 
                sentiment,
                COUNT(*) as count,
                AVG(confidence) as avg_confidence
            FROM analyses 
            GROUP BY sentiment
        ''')

        stats = {}
        total = 0

        for row in c.fetchall():
            sentiment, count, avg_conf = row
            stats[sentiment] = {
                'count': count,
                'avg_confidence': round(avg_conf, 1)
            }
            total += count

        # Calculate percentages
        for sentiment in stats:
            stats[sentiment]['percentage'] = round((stats[sentiment]['count'] / total * 100), 1) if total > 0 else 0

        conn.close()

        return jsonify({
            'stats': stats,
            'total_analyses': total
        })

    except Exception as e:
        return jsonify({'error': f'Error mengambil statistik: {str(e)}'}), 500

@app.route('/download-csv')
def download_csv():
    try:
        conn = sqlite3.connect('sentiment.db')
        c = conn.cursor()
        c.execute("SELECT text, sentiment, polarity, confidence, timestamp FROM analyses ORDER BY timestamp DESC")
        rows = c.fetchall()
        conn.close()

        filename = "sentiment_history.csv"
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Text", "Sentiment", "Polarity", "Confidence", "Timestamp"])
            writer.writerows(rows)

        return send_file(filename, as_attachment=True)

    except Exception as e:
        return jsonify({'error': f'Error saat download CSV: {str(e)}'}), 500
    
@app.route('/upload-csv', methods=['POST'])
def upload_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'Tidak ada file'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nama file kosong'}), 400

    if file and allowed_file(file.filename):
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(file.filename))
        file.save(filepath)

        try:
            conn = sqlite3.connect('sentiment.db')
            c = conn.cursor()

            with open(filepath, encoding="utf-8") as f:
                reader = csv.DictReader(f)

                # cari kolom teks
                fieldnames = {name.lower(): name for name in reader.fieldnames}
                text_col = None
                for col in TEXT_COLUMNS:
                    if col in fieldnames:
                        text_col = fieldnames[col]
                        break

                if not text_col:
                    return jsonify({'error': f'CSV harus punya salah satu kolom: {", ".join(TEXT_COLUMNS)}'}), 400

                for row in reader:
                    text = row[text_col].strip()
                    if not text:
                        continue

                    result = analyzer.analyze_sentiment(text)
                    sentiment = result["sentiment"]
                    polarity = result["polarity"]
                    confidence = result["confidence"]
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                    c.execute('''
                        INSERT INTO analyses (text, sentiment, polarity, confidence, timestamp)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (text[:200], sentiment, polarity, confidence, timestamp))

            conn.commit()
            conn.close()
            return jsonify({'message': 'CSV berhasil dianalisis & disimpan ke database'}), 200

        except Exception as e:
            return jsonify({'error': f'Error membaca CSV: {str(e)}'}), 500
    else:
        return jsonify({'error': 'File harus format CSV'}), 400


if __name__ == '__main__':
    # Initialize database
    init_db()

    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)

    app.run(debug=True, host='0.0.0.0', port=5000)
