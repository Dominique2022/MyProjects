
import re  #Reguläre Ausdrücke – wird für das Parsen des WhatsApp-Chatformats verwendet.
from collections import Counter
import pandas as pd
import seaborn as sns  #Wird für Visualisierungen verwendet 
import streamlit as st #Baut die interaktive Web-App.
import matplotlib.pyplot as plt 
import urlextract #Extrahiert Links aus Text.
import emoji #Erkennt Emojis in Nachrichten. 
from wordcloud import WordCloud #Erstellt eine Wortwolke aus häufig verwendeten Wörtern.
from textblob import TextBlob

def generateDataFrame(file):
   

    # Dateiinhalt lesen mit automatischer Encoding-Erkennung
    raw = file.read()
    try:
        data = raw.decode("utf-8")
    except UnicodeDecodeError:
        data = raw.decode("utf-16")

    data = data.replace('\u202f', ' ').replace('\n', ' ') #Zeilenumbrüche werden durch Leerzeichen ersetzt, um eine flache Textstruktur zu bekommen.

    # Verschiedene mögliche Datumsformate (Android, iOS, mit Punkten oder Schrägstrichen)
    patterns = [
        r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)?\s?-\s',  # Android
        r'\d{1,2}\.\d{1,2}\.\d{2,4},\s\d{1,2}:\d{2}(?::\d{2})?\s?-\s',        # iOS deutsch
        r'\[\d{1,2}\.\d{1,2}\.\d{2,4},\s\d{1,2}:\d{2}(?::\d{2})?\]',          # iOS mit eckigen Klammern
        r'\d{1,2}\s\w+\s\d{2,4},\s\d{1,2}:\d{2}(?::\d{2})?\s?-\s',            # iOS mit Monatsname (z.B. 12 August 2025, 09:15:23 - )
    ]

    dt_format = None
    for p in patterns:
        if re.search(p, data): # Die Schleife durchsucht den Chat-Text (data) nach einem passenden Muster.
            dt_format = p
            break

    if not dt_format:
        raise ValueError("Kein bekanntes WhatsApp-Datumsformat erkannt.")

    # Nachrichten trennen
    msgs = re.split(dt_format, data)[1:]  #teilt den Chattext an jeder Stelle, wo ein Datum vorkommt. erstes leeres Element weglassen.
    date_times = re.findall(dt_format, data)  # gibt die Liste aller Datums-Strings zurück

    date = []
    time = []
    for dt in date_times:
        # Datum extrahieren (egal ob . oder /)
        d = re.search(r'\d{1,2}[./]\d{1,2}[./]\d{2,4}', dt) #sucht im Zeitstempel nur das Datum
        t = re.search(r'\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)?', dt)
        date.append(d.group() if d else "")
        time.append(t.group() if t else "")
        
     #Zerlegt jede Nachricht in Benutzer und Nachrichtentext.  
    users = []
    message = []
    for m in msgs:
        s = re.split(r'([\w\W]+?):\s', m) # Doppelpunkt entfernen
        if len(s) < 3:
            users.append("Notifications") 
            message.append(s[0])
        else:
            users.append(s[1])
            message.append(s[2])

    df = pd.DataFrame(list(zip(date, time, users, message)), columns=["Date", "Time(U)", "User", "Message"])
    return df




def getUsers(df):
    users = df['User'].unique().tolist() # extrahiert alle eindeutigen Benutzer aus einem WhatsApp-Chat-DataFrame# Filtert eindeutige Werte
    users.sort() # Sortiert die Liste alphabetisch
    users.remove('Notifications') # Entfernt den Eintrag "Notifications" aus der Liste (da Systemnachrichten oft nicht analysiert werden sollen).
    users.insert(0, 'Everyone')  # Fügt den String "Everyone" am Anfang der Liste ein.
    return users


def PreProcess(df,dayf): #bereitet den WhatsApp-Chat-DataFrame für tiefergehende Analysen vor, indem sie Datum und Uhrzeit in strukturierte Spalten aufteilt.
    df['Date'] = pd.to_datetime(df['Date'], dayfirst=dayf)
    df['Time'] = pd.to_datetime(df['Time(U)']).dt.time
    df['year'] = df['Date'].apply(lambda x: int(str(x)[:4]))
    df['month'] = df['Date'].apply(lambda x: int(str(x)[5:7]))
    df['date'] = df['Date'].apply(lambda x: int(str(x)[8:10]))
    df['day'] = df['Date'].apply(lambda x: x.day_name())
    df['hour'] = df['Time'].apply(lambda x: int(str(x)[:2]))
    df['month_name'] = df['Date'].apply(lambda x: x.month_name())
    return df


def getStats(df):
    media = df[df['Message'] == "<Media omitted> "] # Zählt, wie viele Medien gesendet wurden. # Das erstellt einen neuen DataFrame media
    media_cnt = media.shape[0]  #.shape gibt (Zeilenanzahl, Spaltenanzahl) zurück.
    df.drop(media.index, inplace=True) # Medien-Zeilen aus df entfernen
    deleted_msgs = df[df['Message'] == "This message was deleted "]
    deleted_msgs_cnt = deleted_msgs.shape[0]
    df.drop(deleted_msgs.index, inplace=True)
    temp = df[df['User'] == 'Notifications']
    df.drop(temp.index, inplace=True)
    print("h4") # Um zu testen, ob der Code nicht hängt oder abstürzt.
    extractor = urlextract.URLExtract() #Legt ein Tool an, das Texte nach URLs durchsuchen kann.
    print("h3") 
    links = []
    for msg in df['Message']:
        x = extractor.find_urls(msg)
        if x:
            links.extend(x) # Falls in einer Nachricht ein oder mehrere Links sind, werden sie zu links hinzugefügt.
    links_cnt = len(links) #Anzahl der link
    word_list = []
    for msg in df['Message']:
        word_list.extend(msg.split())
    word_count = len(word_list)
    msg_count = df.shape[0]
    return df, media_cnt, deleted_msgs_cnt, links_cnt, word_count, msg_count


def getEmoji(df):
    emojis = []
    for message in df['Message']:
        emojis.extend([c for c in message if c in emoji.EMOJI_DATA])
    return pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis)))) # Sortiert die Emojis nach Häufigkeit (meistbenutzte zuerst).


def getMonthlyTimeline(df):

    df.columns = df.columns.str.strip() # Entfernt überflüssige Leerzeichen am Anfang oder Ende jedes Spaltennamens.
    df=df.reset_index() # Macht die Gruppierung wieder zu einem normalen DataFrame.
    timeline = df.groupby(['year', 'month']).count()['Message'].reset_index() # Bündelt alle Nachrichten nach Jahr und Monat. zählt, wie viele Zeilen es in jeder Gruppe gibt.
    time = [] 
    for i in range(timeline.shape[0]):  
        time.append(str(timeline['month'][i]) + "-" + str(timeline['year'][i]))  # zB : 3-2024
    timeline['time'] = time # Fügt die fertige Liste time als neue Spalte in den DataFrame timeline ein.
    return timeline


def MostCommonWords(df): #Definiert die Funktion MostCommonWords, die ein pandas DataFrame df (mit einer Spalte "Message") als Eingabe bekommt.
    f = open('stop_hinglish.txt') #Öffnet die Datei stop_hinglish.txt, in der eine Liste von Wörtern steht, die ignoriert werden sollen (Stoppwörter).
    stop_words = f.read() #liest den gesamten Dateiinhalt als String ein.
    f.close() # schließt die Datei wieder
    words = []
    for message in df['Message']:
        for word in message.lower().split(): # Wandelt die Nachricht in Kleinbuchstaben um (lower()), damit z. B. „Hallo“ und „hallo“ gleich behandelt werden.
            if word not in stop_words:
                words.append(word)
    return pd.DataFrame(Counter(words).most_common(20)) # zählt, wie oft jedes Wort vorkommt.gibt die 20 am häufigsten vorkommenden Wörter zurück.


def getSentiment(df):
    """
    Analysiert die Stimmung jeder Nachricht im DataFrame.
    Fügt eine Spalte 'Sentiment' hinzu: 
    -1 = negativ, 0 = neutral, 1 = positiv
    Gibt außerdem eine Statistik zurück (Durchschnitt pro User, Zeitverlauf).
    """
    sentiments = []  #Erstellt eine leere Liste → hier werden die berechneten Werte (-1, 0, 1) gespeichert.
    for msg in df['Message']:  #Schleife über alle Nachrichten in der Spalte "Message".
        try:
            analysis = TextBlob(str(msg)).sentiment.polarity  #analysiert den Text der Nachricht.gibt einen Wert zwischen -1 und +1 zurück:
            if analysis > 0.1:
                sentiments.append(1)   # positiv
            elif analysis < -0.1:
                sentiments.append(-1)  # negativ
            else:
                sentiments.append(0)   # neutral
        except:
            sentiments.append(0)  # falls Fehler, neutral setzen

    df['Sentiment'] = sentiments  #Fügt die neue Spalte "Sentiment" in das DataFrame ein.

    # Statistik: Anteil pro User
    sentiment_stats = df.groupby('User')['Sentiment'].mean().reset_index()
    sentiment_stats['Sentiment_Label'] = sentiment_stats['Sentiment'].apply(
        lambda x: '😊 Positiv' if x > 0 else ('😐 Neutral' if x == 0 else '😡 Negativ') #Jeder Zahl (-1, 0, 1) wird ein Emoji + Text zugeordnet:
    )

    # Zeitverlauf (monatlich aggregiert)
    timeline = df.groupby(pd.Grouper(key='Date', freq='M'))['Sentiment'].mean().reset_index()

    return df, sentiment_stats, timeline


#Reaktionsgeschwindigkeit messen

def get_response_times(df):
    response_times = {user: [] for user in df["User"].unique() if user != "Everyone"} #alle User-Namen im Chat.Jeder User bekommt eine leere Liste, wo später die Antwortzeiten gespeichert werden.

    for i in range(len(df) - 1):  #Iteriert durch alle Nachrichten, bis zur vorletzten (-1)
        current_user = df.iloc[i]["User"]   #Holt den Schreiber der aktuellen Nachricht
        next_user = df.iloc[i+1]["User"]     #Schreiber der nächsten Nachricht

        if current_user != next_user:  # Antwort von jemand anderem.,Hat die nächste Nachricht ein anderer User geschrieben?
            t1 = df.iloc[i]["Date"]     #Holt die Zeitstempel (Datetime-Objekte) der aktuellen (t1) und der nächsten Nachricht (t2).
            t2 = df.iloc[i+1]["Date"]
            diff = (t2 - t1).total_seconds() / 60  #Berechnet den Zeitunterschied zwischen beiden Nachrichten in Minuten
            response_times[next_user].append(diff)

    # Durchschnittszeiten berechnen
    avg_response = {user: (sum(times)/len(times) if times else None)   #Mittelwert der Antwortzeiten
                    for user, times in response_times.items()}

    return avg_response



def dailytimeline(df):
    df['taarek'] = df['Date'] #Erstellt eine neue Spalte taarek (Hindi/Urdu für „Datum“). Sie ist eine Kopie der Spalte Date
    daily_timeline = df.groupby('taarek').count()['Message'].reset_index() # zählt, wie viele Nachrichten (Message) an diesem Tag geschrieben wurden.
    fig, ax = plt.subplots() #Erstellt eine neue Matplotlib-Figur (fig) und eine Zeichenfläche (ax).
    #ax.figure(figsize=(100, 80))
    ax.plot(daily_timeline['taarek'], daily_timeline['Message'])
    ax.set_ylabel("Messages Sent")
    st.title('Daily Timeline')
    st.pyplot(fig) #Rendert das Matplotlib-Diagramm fig direkt in der Streamlit-App.

def WeekAct(df):
    x = df['day'].value_counts() #Zählt, wie oft jeder Wochentag in der Spalte day vorkommt.
    fig, ax = plt.subplots()
    ax.bar(x.index, x.values) #Erstellt ein Balkendiagramm
    ax.set_xlabel("Days") # #Beschriftet die X-Achse mit "Days" und die Y-Achse mit "Message Sent".
    ax.set_ylabel("Message Sent")
    plt.xticks(rotation='vertical')
    st.pyplot(fig)

def MonthAct(df):
    x = df['month_name'].value_counts()
    fig, ax = plt.subplots()
    ax.bar(x.index, x.values)
    ax.set_xlabel("Months")
    ax.set_ylabel("Message Sent")
    plt.xticks(rotation='vertical')
    st.pyplot(fig)

def activity_heatmap(df):  # erstellt Daten für eine Zeit-gegen-Wochentag-Heatmap der Chataktivität.
    period = []
    for hour in df[['day', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period #Die neue Spalte period wird in den DataFrame eingefügt.
    user_heatmap = df.pivot_table(index='day', columns='period', values='Message', aggfunc='count').fillna(0)
    return user_heatmap

def create_wordcloud(df):

    f = open('stop_hinglish.txt', 'r')  #Öffnet die Datei stop_hinglish.txt.
    stop_words = f.read()
    f.close()
    def remove_stop_words(message):
        y = []
        for word in message.lower().split():
            if word not in stop_words:
                y.append(word)
        return " ".join(y)

    wc = WordCloud(width=500,height=500,min_font_size=10,background_color='white') #Erstellt ein WordCloud-Objekt mit:
    df['Message'] = df['Message'].apply(remove_stop_words) # Wendet die Hilfsfunktion remove_stop_words auf jede Nachricht in der "Message"-Spalte an.
    df_wc = wc.generate(df['Message'].str.cat(sep=" ")) #  fügt alle Nachrichten zu einem einzigen langen String zusammen, getrennt durch Leerzeichen.
    return df_wc
