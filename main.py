import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import seaborn as sns
import functions

st.title('WhatsApp Chat Analyzer') #Titel der Streamlit-App (oben im Browser sichtbar).
file1 = st.file_uploader("Upload First Chat", key="file1")
file2 = st.file_uploader("Upload Second Chat", key="file2") #Erstellt einen Dateiuploader.Nutzer kann hier eine WhatsApp-Export-Datei hochladen (.txt)

 #Erste Session States für die Buttons
if 'show_chat1' not in st.session_state:
    st.session_state.show_chat1 = False
if 'show_chat2' not in st.session_state:
    st.session_state.show_chat2 = False

if file1:
    df = functions.generateDataFrame(file1)   #Wenn eine Datei hochgeladen wird ,wird sie in ein DataFrame (df) umgewandelt.
    try:
        dayfirst = st.radio("Select Date Format for chat 1:",('dd-mm-yy', 'mm-dd-yy'), key="format1") #Radio-Button in der App, um das Datumsformat auszuwählen.
        if dayfirst=='dd-mm-yy': #Speichert die Auswahl als Boolean
            dayfirst=True
        else:
            dayfirst=False
        users = functions.getUsers(df)
        users_s1 = st.sidebar.selectbox("Select User to View Analysis", users,key="user1") #Erstellt ein Dropdown-Menü in der Seitenleiste.Nutzer kann einen User auswählen.
        selected_user=""

        if st.sidebar.button("Show Analysis for chat 1",key="btn_chat1"): #Wenn Nutzer auf den Button klickt, wird die Analyse gestartet für den ausgewählten User.
            st.session_state.show_chat1 = True
            
            
        if st.session_state.show_chat1:
            selected_user = users_s1   

            st.title("Showing Reults for : " + selected_user) 
            df = functions.PreProcess(df,dayfirst)
            if selected_user != "Everyone":
                df = df[df['User'] == selected_user]
            df, media_cnt, deleted_msgs_cnt, links_cnt, word_count, msg_count = functions.getStats(df)
            st.title("Chat Statistics")
            stats_c = ["Total Messages", "Total Words", "Media Shared", "Links Shared", "Messages Deleted"]
            c1, c2, c3, c4, c5 = st.columns(5)  #Erstellt 5 Spalten nebeneinander für die Kennzahlen
            with c1:
                st.subheader(stats_c[0]) #Zeigt die erste Statistik (Nachrichtenanzahl).
                st.title(msg_count)
            with c2:
                st.subheader(stats_c[1])
                st.title(word_count)
            with c3:
                st.subheader(stats_c[2])
                st.title(media_cnt)
            with c4:
                st.subheader(stats_c[3])
                st.title(links_cnt)
            with c5:
                st.subheader(stats_c[4])
                st.title(deleted_msgs_cnt)

            # User Activity Count
            if selected_user == 'Everyone': #Wenn ein einzelner User ausgewählt wurde filtert nur dessen Nachrichten.Sonst bleibt alles drin.
                x = df['User'].value_counts().head()
                name = x.index
                count = x.values
                st.title("Messaging Frequency")
                st.subheader('Messaging Percentage Count of Users')
                col1, col2 = st.columns(2)
                with col1:
                    st.dataframe(round((df['User'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
                    columns={'User': 'name', 'count': 'percent'}))
                with col2:
                    fig, ax = plt.subplots()
                    ax.bar(name, count)
                    ax.set_xlabel("Users")
                    ax.set_ylabel("Message Sent")
                    plt.xticks(rotation='vertical')
                    st.pyplot(fig)
                    
                    # --- Sentiment Analyse ---
                st.title("Sentiment Analysis")
                st.subheader("Durchschnittliche Stimmung pro User")
                    
                df, sentiment_stats, sentiment_timeline = functions.getSentiment(df)

                col1, col2 = st.columns(2) #teilt den Bildschirm in zwei Spalten: links (col1) und rechts (col2).
                    
                with col1:
                    st.dataframe(sentiment_stats)
                    fig, ax = plt.subplots()
                    ax.bar(sentiment_stats['User'], sentiment_stats['Sentiment'])
                    ax.set_ylabel("Sentiment (−1 negativ, +1 positiv)")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)
                with col2: 
                    st.subheader("Stimmung im Zeitverlauf")
                    fig, ax = plt.subplots()
                    ax.plot(sentiment_timeline['Date'], sentiment_timeline['Sentiment'], marker='o')
                    ax.set_ylabel("Sentiment")
                    ax.set_xlabel("Zeit")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)
             
                 #Reaktionsgeschwindigkeit messen-----
                # Antwortgeschwindigkeit Analyse
                st.title("Antwortgeschwindigkeit")
                response_times = functions.get_response_times(df)

                response_df = pd.DataFrame.from_dict(response_times, orient='index', columns=['Durchschnitt (Minuten)'])
                response_df = response_df.sort_values(by="Durchschnitt (Minuten)")

                st.dataframe(response_df)

                fig, ax = plt.subplots()
                ax.bar(response_df.index, response_df['Durchschnitt (Minuten)'])
                ax.set_ylabel("Durchschnittliche Antwortzeit (Minuten)")
                plt.xticks(rotation=45)
                st.pyplot(fig)                   
                    
                

            # Emoji
            emojiDF = functions.getEmoji(df) #Ruft Emoji-Statistik ab (Häufigkeit Emojis).
            st.title("Emoji Analysis")
            col1, col2 = st.columns(2)

            with col1:
                st.dataframe(emojiDF)
            with col2:
                fig, ax = plt.subplots()
                ax.pie(emojiDF[1].head(), labels=emojiDF[0].head(), autopct="%0.2f", shadow=True) #Erstellt ein Kreisdiagramm für die häufigsten Emojis.
                plt.legend()
                st.pyplot(fig)

            # Common Word
            commonWord = functions.MostCommonWords(df)
            fig, ax = plt.subplots()
            ax.bar(commonWord[0], commonWord[1]) #Zeigt die häufigsten Wörter als Balkendiagramm.
            ax.set_xlabel("Words")
            ax.set_ylabel("Frequency")
            plt.xticks(rotation='vertical')
            st.title('Most Frequent Words Used In Chat')
            st.pyplot(fig)

            # Monthly Timeline
            timeline = functions.getMonthlyTimeline(df)
            fig, ax = plt.subplots()
            ax.plot(timeline['time'], timeline['Message'])  #Zeitreihe: Anzahl Nachrichten pro Monat.
            ax.set_xlabel("Month")
            ax.set_ylabel("Messages Sent")
            plt.xticks(rotation='vertical')
            st.title('Monthly Timeline')
            st.pyplot(fig)

            # Daily Timeline
            functions.dailytimeline(df)

            st.title('Most Busy Days')
            functions.WeekAct(df)
            st.title('Most Busy Months')
            functions.MonthAct(df)

            # WordCloud
            st.title("Wordcloud")
            df_wc = functions.create_wordcloud(df) #Erstellt eine Wordcloud aus den am meisten genutzten Wörtern.
            fig, ax = plt.subplots()
            ax.imshow(df_wc)
            st.pyplot(fig)

            st.title("Weekly Activity Map")
            user_heatmap = functions.activity_heatmap(df) #Zeigt ein Heatmap-Diagramm: Wann wird am meisten geschrieben (Wochentag + Uhrzeit)
            fig, ax = plt.subplots()
            ax = sns.heatmap(user_heatmap)
            st.pyplot(fig)

    
    except Exception as e:
        st.subheader("Unable to Process Your Request") #Fängt Fehler ab falls etwas nicht klappt, zeigt eine Fehlermeldung an.



if file2:
    df = functions.generateDataFrame(file2)   #Wenn eine Datei hochgeladen wird ,wird sie in ein DataFrame (df) umgewandelt.
    try:
        dayfirst = st.radio("Select Date Format for chat 2:",('dd-mm-yy', 'mm-dd-yy'),key="format2") #Radio-Button in der App, um das Datumsformat auszuwählen.
        if dayfirst=='dd-mm-yy': #Speichert die Auswahl als Boolean
            dayfirst=True
        else:
            dayfirst=False
        users = functions.getUsers(df)
        users_s2 = st.sidebar.selectbox("Select User for chat 2", users,key= "user2") #Erstellt ein Dropdown-Menü in der Seitenleiste.Nutzer kann einen User auswählen.
        selected_user=""

        if st.sidebar.button("Show Analysis for chat2",key="btn_chat2"): #Wenn Nutzer auf den Button klickt, wird die Analyse gestartet für den ausgewählten User.
            st.session_state.show_chat2 = True
        if st.session_state.show_chat2:
            selected_user = users_s2  
            st.title("Showing Results for : " + selected_user) 
            df = functions.PreProcess(df,dayfirst)
            if selected_user != "Everyone":
                df = df[df['User'] == selected_user]
            df, media_cnt, deleted_msgs_cnt, links_cnt, word_count, msg_count = functions.getStats(df)
            st.title("Chat Statistics")
            stats_c = ["Total Messages", "Total Words", "Media Shared", "Links Shared", "Messages Deleted"]
            c1, c2, c3, c4, c5 = st.columns(5)  #Erstellt 5 Spalten nebeneinander für die Kennzahlen
            with c1:
                st.subheader(stats_c[0]) #Zeigt die erste Statistik (Nachrichtenanzahl).
                st.title(msg_count)
            with c2:
                st.subheader(stats_c[1])
                st.title(word_count)
            with c3:
                st.subheader(stats_c[2])
                st.title(media_cnt)
            with c4:
                st.subheader(stats_c[3])
                st.title(links_cnt)
            with c5:
                st.subheader(stats_c[4])
                st.title(deleted_msgs_cnt)

            # User Activity Count
            if selected_user == 'Everyone': #Wenn ein einzelner User ausgewählt wurde filtert nur dessen Nachrichten.Sonst bleibt alles drin.
                x = df['User'].value_counts().head()
                name = x.index
                count = x.values
                st.title("Messaging Frequency")
                st.subheader('Messaging Percentage Count of Users')
                col1, col2 = st.columns(2)
                with col1:
                    st.dataframe(round((df['User'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
                    columns={'User': 'name', 'count': 'percent'}))
                with col2:
                    fig, ax = plt.subplots()
                    ax.bar(name, count)
                    ax.set_xlabel("Users")
                    ax.set_ylabel("Message Sent")
                    plt.xticks(rotation='vertical')
                    st.pyplot(fig)
                    
                    # --- Sentiment Analyse ---
                st.title("Sentiment Analysis")
                st.subheader("Durchschnittliche Stimmung pro User")
                    
                df, sentiment_stats, sentiment_timeline = functions.getSentiment(df)

                col1, col2 = st.columns(2) #teilt den Bildschirm in zwei Spalten: links (col1) und rechts (col2).
                    
                with col1:
                    st.dataframe(sentiment_stats)
                    fig, ax = plt.subplots()
                    ax.bar(sentiment_stats['User'], sentiment_stats['Sentiment'])
                    ax.set_ylabel("Sentiment (−1 negativ, +1 positiv)")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)
                with col2: 
                    st.subheader("Stimmung im Zeitverlauf")
                    fig, ax = plt.subplots()
                    ax.plot(sentiment_timeline['Date'], sentiment_timeline['Sentiment'], marker='o')
                    ax.set_ylabel("Sentiment")
                    ax.set_xlabel("Zeit")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)
             
                 #Reaktionsgeschwindigkeit messen-----
                # Antwortgeschwindigkeit Analyse
                st.title("Antwortgeschwindigkeit")
                response_times = functions.get_response_times(df)

                response_df = pd.DataFrame.from_dict(response_times, orient='index', columns=['Durchschnitt (Minuten)'])
                response_df = response_df.sort_values(by="Durchschnitt (Minuten)")

                st.dataframe(response_df)

                fig, ax = plt.subplots()
                ax.bar(response_df.index, response_df['Durchschnitt (Minuten)'])
                ax.set_ylabel("Durchschnittliche Antwortzeit (Minuten)")
                plt.xticks(rotation=45)
                st.pyplot(fig)                   
                    
                

            # Emoji
            emojiDF = functions.getEmoji(df) #Ruft Emoji-Statistik ab (Häufigkeit Emojis).
            st.title("Emoji Analysis")
            col1, col2 = st.columns(2)

            with col1:
                st.dataframe(emojiDF)
            with col2:
                fig, ax = plt.subplots()
                ax.pie(emojiDF[1].head(), labels=emojiDF[0].head(), autopct="%0.2f", shadow=True) #Erstellt ein Kreisdiagramm für die häufigsten Emojis.
                plt.legend()
                st.pyplot(fig)

            # Common Word
            commonWord = functions.MostCommonWords(df)
            fig, ax = plt.subplots()
            ax.bar(commonWord[0], commonWord[1]) #Zeigt die häufigsten Wörter als Balkendiagramm.
            ax.set_xlabel("Words")
            ax.set_ylabel("Frequency")
            plt.xticks(rotation='vertical')
            st.title('Most Frequent Words Used In Chat')
            st.pyplot(fig)

            # Monthly Timeline
            timeline = functions.getMonthlyTimeline(df)
            fig, ax = plt.subplots()
            ax.plot(timeline['time'], timeline['Message'])  #Zeitreihe: Anzahl Nachrichten pro Monat.
            ax.set_xlabel("Month")
            ax.set_ylabel("Messages Sent")
            plt.xticks(rotation='vertical')
            st.title('Monthly Timeline')
            st.pyplot(fig)

            # Daily Timeline
            functions.dailytimeline(df)

            st.title('Most Busy Days')
            functions.WeekAct(df)
            st.title('Most Busy Months')
            functions.MonthAct(df)

            # WordCloud
            st.title("Wordcloud")
            df_wc = functions.create_wordcloud(df) #Erstellt eine Wordcloud aus den am meisten genutzten Wörtern.
            fig, ax = plt.subplots()
            ax.imshow(df_wc)
            st.pyplot(fig)

            st.title("Weekly Activity Map")
            user_heatmap = functions.activity_heatmap(df) #Zeigt ein Heatmap-Diagramm: Wann wird am meisten geschrieben (Wochentag + Uhrzeit)
            fig, ax = plt.subplots()
            ax = sns.heatmap(user_heatmap)
            st.pyplot(fig)

    
    except Exception as e:
        st.subheader("Unable to Process Your Request") #Fängt Fehler ab falls etwas nicht klappt, zeigt eine Fehlermeldung an.


if file1 and file2:
    if st.sidebar.button("Show Analysis for 2 Chats", key="btn_both"):
        try:
            st.title("📊 Vergleich der beiden Chats")
            
            # Datumsformat für beide Chats abfragen
            st.subheader("📅 Datumsformat auswählen")
            col1, col2 = st.columns(2)
            with col1:
                dayfirst1_option = st.radio("Chat 1 Format:", 
                                          ['dd-mm-yy', 'mm-dd-yy'], 
                                          key="both_format1")
                dayfirst1 = dayfirst1_option == 'dd-mm-yy'
            
            with col2:
                dayfirst2_option = st.radio("Chat 2 Format:", 
                                          ['dd-mm-yy', 'mm-dd-yy'], 
                                          key="both_format2")
                dayfirst2 = dayfirst2_option == 'dd-mm-yy'
            
            # Progress Anzeige
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Chat 1 verarbeiten MIT dayfirst Parameter
            status_text.text("Verarbeite Chat 1...")
            file1.seek(0)
            try:
                df1 = functions.generateDataFrame(file1)
                df1 = functions.PreProcess(df1, dayfirst1)
                df1, media1, deleted1, links1, words1, msgs1 = functions.getStats(df1)
                # Sentiment-Analyse für Chat 1
                df1_sentiment, sentiment_stats1, sentiment_timeline1 = functions.getSentiment(df1)
                progress_bar.progress(30)
            except Exception as e:
                st.error(f"Fehler bei Chat 1: {str(e)}")
                progress_bar.empty()
                status_text.empty()
                st.stop()
            
            # Chat 2 verarbeiten MIT dayfirst Parameter
            status_text.text("Verarbeite Chat 2...")
            file2.seek(0)
            try:
                df2 = functions.generateDataFrame(file2)
                df2 = functions.PreProcess(df2, dayfirst2)
                df2, media2, deleted2, links2, words2, msgs2 = functions.getStats(df2)
                # Sentiment-Analyse für Chat 2
                df2_sentiment, sentiment_stats2, sentiment_timeline2 = functions.getSentiment(df2)
                progress_bar.progress(60)
            except Exception as e:
                st.error(f"Fehler bei Chat 2: {str(e)}")
                progress_bar.empty()
                status_text.empty()
                st.stop()
            
            # Emoji-Analyse für beide Chats
            status_text.text("Analysiere Emojis...")
            emojiDF1 = functions.getEmoji(df1)
            emojiDF2 = functions.getEmoji(df2)
            
            # Positive Emojis definieren (können Sie anpassen)
            positive_emojis = ['😂', '❤️', '😊', '🥰', '👍', '🎉', '😍', '✨', '🙏', '🥳']
            
            # Zähle positive Emojis in beiden Chats
            positive_emojis_count1 = 0
            positive_emojis_count2 = 0
            
            if emojiDF1 is not None and len(emojiDF1) > 0:
                for i in range(len(emojiDF1[0])):
                    if emojiDF1[0][i] in positive_emojis:
                        positive_emojis_count1 += emojiDF1[1][i]
            
            if emojiDF2 is not None and len(emojiDF2) > 0:
                for i in range(len(emojiDF2[0])):
                    if emojiDF2[0][i] in positive_emojis:
                        positive_emojis_count2 += emojiDF2[1][i]
            
            progress_bar.progress(80)
            
            # Rest des Vergleichs-Codes...
            st.subheader("📈 Grundlegende Statistiken")
            
            comparison_data = {
                "Metrik": ["Nachrichten", "Wörter", "Medien", "Links", "Gelöschte Nachrichten"],
                "Chat 1": [msgs1, words1, media1, links1, deleted1],
                "Chat 2": [msgs2, words2, media2, links2, deleted2]
            }
            
            comparison_df = pd.DataFrame(comparison_data)
            st.dataframe(comparison_df)
            
            # Sentiment-Vergleich
            st.subheader("😊 Sentiment-Vergleich")
            
            # Durchschnittliches Sentiment berechnen
            avg_sentiment1 = sentiment_stats1['Sentiment'].mean() if not sentiment_stats1.empty else 0
            avg_sentiment2 = sentiment_stats2['Sentiment'].mean() if not sentiment_stats2.empty else 0
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Durchschnittliches Sentiment Chat 1", f"{avg_sentiment1:.2f}")
                st.write("**Sentiment-Bewertung:**")
                st.write("-1.0 (sehr negativ) bis +1.0 (sehr positiv)")
                
            with col2:
                st.metric("Durchschnittliches Sentiment Chat 2", f"{avg_sentiment2:.2f}")
                # Zeige wer positiver ist
                if avg_sentiment1 > avg_sentiment2:
                    st.success("📈 Chat 1 ist positiver!")
                elif avg_sentiment2 > avg_sentiment1:
                    st.success("📈 Chat 2 ist positiver!")
                else:
                    st.info("🤝 Beide Chats haben ähnliches Sentiment")
            
            # Emoji-Vergleich
            st.subheader("😊 Positive Emoji-Vergleich")
            
            emoji_col1, emoji_col2 = st.columns(2)
            with emoji_col1:
                st.metric("Positive Emojis Chat 1", positive_emojis_count1)
                if emojiDF1 is not None and len(emojiDF1) > 0:
                    st.write("**Top-Emojis:**")
                    for i in range(min(3, len(emojiDF1[0]))):
                        st.write(f"{emojiDF1[0][i]}: {emojiDF1[1][i]}")
            
            with emoji_col2:
                st.metric("Positive Emojis Chat 2", positive_emojis_count2)
                if emojiDF2 is not None and len(emojiDF2) > 0:
                    st.write("**Top-Emojis:**")
                    for i in range(min(3, len(emojiDF2[0]))):
                        st.write(f"{emojiDF2[0][i]}: {emojiDF2[1][i]}")
            
            # Wer hat mehr positive Emojis?
            if positive_emojis_count1 > positive_emojis_count2:
                st.success(f"🎉 Chat 1 verwendet mehr positive Emojis! (+{positive_emojis_count1 - positive_emojis_count2})")
            elif positive_emojis_count2 > positive_emojis_count1:
                st.success(f"🎉 Chat 2 verwendet mehr positive Emojis! (+{positive_emojis_count2 - positive_emojis_count1})")
            else:
                st.info("🤝 Beide Chats verwenden gleich viele positive Emojis")
            
            # Balkendiagramm für den Vergleich
            st.subheader("📊 Vergleich als Diagramm")
            
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
            
            # 1. Grundlegende Metriken
            metrics = ["Nachrichten", "Wörter", "Medien", "Links", "Gelöschte Nachrichten"]
            chat1_values = [msgs1, words1, media1, links1, deleted1]
            chat2_values = [msgs2, words2, media2, links2, deleted2]
            
            x = np.arange(len(metrics))
            width = 0.35
            ax1.bar(x - width/2, chat1_values, width, label='Chat 1', alpha=0.8)
            ax1.bar(x + width/2, chat2_values, width, label='Chat 2', alpha=0.8)
            ax1.set_xlabel('Metriken')
            ax1.set_ylabel('Anzahl')
            ax1.set_title('Grundlegende Statistiken')
            ax1.set_xticks(x)
            ax1.set_xticklabels(metrics, rotation=45)
            ax1.legend()
            
            # 2. Sentiment-Vergleich
            sentiments = [avg_sentiment1, avg_sentiment2]
            chats = ['Chat 1', 'Chat 2']
            colors = ['green' if s >= 0 else 'red' for s in sentiments]
            ax2.bar(chats, sentiments, color=colors, alpha=0.8)
            ax2.set_ylabel('Sentiment Score')
            ax2.set_title('Durchschnittliches Sentiment')
            ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
            
            # 3. Positive Emojis Vergleich
            ax3.bar(['Chat 1', 'Chat 2'], [positive_emojis_count1, positive_emojis_count2], 
                   color=['lightblue', 'lightgreen'], alpha=0.8)
            ax3.set_ylabel('Anzahl')
            ax3.set_title('Positive Emojis Vergleich')
            
            # 4. Sentiment-Verteilung (Boxplot)
            if not sentiment_stats1.empty and not sentiment_stats2.empty:
                data = [sentiment_stats1['Sentiment'], sentiment_stats2['Sentiment']]
                ax4.boxplot(data, labels=['Chat 1', 'Chat 2'])
                ax4.set_ylabel('Sentiment Score')
                ax4.set_title('Sentiment-Verteilung')
                ax4.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
            
            plt.tight_layout()
            st.pyplot(fig)
            
            
            # Zusätzliche Analyse: längster Zeitraum
            st.subheader("📅 Zeitraum-Vergleich")
            try:
                period1 = f"{df1['Date'].min().date()} bis {df1['Date'].max().date()}"
                period2 = f"{df2['Date'].min().date()} bis {df2['Date'].max().date()}"
                st.write(f"📅 Chat 1: {period1}")
                st.write(f"📅 Chat 2: {period2}")
            except:
                st.write("Zeitraum konnte nicht ermittelt werden")
            
            progress_bar.progress(100)
            status_text.text("Vergleich abgeschlossen! ✅")
            
        except Exception as e:
            st.error(f"Unerwarteter Fehler: {str(e)}")