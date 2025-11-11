import streamlit as st
from collections import deque
import datetime
import os

# Node for linked list
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

# Linked list for permanent storage
class LinkedList:
    def __init__(self):
        self.head = None

    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
            return
        current = self.head
        while current.next:
            current = current.next
        current.next = new_node

    def display(self):
        current = self.head
        history = []
        while current:
            history.append(current.data)
            current = current.next
        return history

# Wearable Logger class
class WearableLogger:
    def __init__(self, user_name, queue_limit=3):
        self.user_name = user_name
        self.current_log = deque(maxlen=queue_limit)
        self.history = LinkedList()
        self.file_name = f"{self.user_name}_logs.txt"
        self.load_history()

    def load_history(self):
        if os.path.exists(self.file_name):
            with open(self.file_name, "r") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self.history.append(line)
                        self.current_log.append(line)

    def log_data(self, heart_rate, blood_pressure):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} | {self.user_name} | Heart Rate: {heart_rate} bpm | BP: {blood_pressure} mmHg"
        self.current_log.append(log_entry)
        self.history.append(log_entry)
        with open(self.file_name, "a") as f:
            f.write(log_entry + "\n")

        alerts = []
        try:
            systolic, diastolic = map(int, blood_pressure.split("/"))
            hr = int(heart_rate)
            if hr < 60 or hr > 100:
                alerts.append("⚠️ Abnormal Heart Rate!")
            if systolic < 90 or systolic > 130 or diastolic < 60 or diastolic > 85:
                alerts.append("⚠️ Abnormal Blood Pressure!")
        except ValueError:
            alerts.append("❌ Invalid input format.")
        return alerts

    def show_current_log(self):
        return list(self.current_log)

    def show_history(self):
        return self.history.display()

    def summary(self):
        hr_list = []
        for entry in self.history.display():
            try:
                hr = int(entry.split("Heart Rate: ")[1].split(" bpm")[0])
                hr_list.append(hr)
            except (ValueError, IndexError):
                continue
        if hr_list:
            avg_hr = sum(hr_list)/len(hr_list)
            max_hr = max(hr_list)
            min_hr = min(hr_list)
            return avg_hr, max_hr, min_hr
        return 0,0,0


# ================= STREAMLIT UI ==================
st.title("💓 Smart Healthcare Wearable Logger")

user_name = st.text_input("Enter your name:")

if user_name:
    logger = WearableLogger(user_name)

    st.subheader("📥 Enter Health Data")
    heart_rate = st.text_input("Heart Rate (bpm):")
    blood_pressure = st.text_input("Blood Pressure (systolic/diastolic):")

    if st.button("Log Data"):
        if heart_rate and blood_pressure:
            alerts = logger.log_data(heart_rate, blood_pressure)
            st.success("✅ Data logged successfully!")
            for alert in alerts:
                st.warning(alert)
        else:
            st.error("Please fill both Heart Rate and Blood Pressure.")

    st.divider()

    st.subheader("📊 Real-Time Log (Last 3 entries)")
    current_logs = logger.show_current_log()
    if current_logs:
        st.write(current_logs)
    else:
        st.info("No logs yet.")

    st.subheader("🗂️ Permanent History")
    history = logger.show_history()
    if history:
        st.write(history)
    else:
        st.info("No history found.")

    avg_hr, max_hr, min_hr = logger.summary()
    if avg_hr > 0:
        st.subheader("📈 Summary")
        st.metric("Average Heart Rate", f"{avg_hr:.2f} bpm")
        st.metric("Highest Heart Rate", f"{max_hr} bpm")
        st.metric("Lowest Heart Rate", f"{min_hr} bpm")
else:
    st.info("👤 Please enter your name to start logging data.")
