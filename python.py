#!/usr/bin/env python3

import paho.mqtt.client as mqtt
import time
import json
import datetime
import mysql.connector

# Database connection
mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Kongu.eie@2022",
    database="analytic"
)
cursor = mydb.cursor()
print("DB Connected")

status1 = ''   # Global status
topic = "kongu"

# Function to extract the data from Photoelectric sensor
def PES(msg, devaddr):
    global status1
    qry = "UPDATE photo_electric_sensor SET status="
    s = ''

    # Smoke alarm check
    if msg[4:6] == "00":
        s = "smoke alarm:ON,"
        status1 = "off"  # Send OFF signal
    else:
        s = "smoke alarm:OFF,"
        status1 = "on"

    # Sensor data
    x1 = msg[6:8]
    res = bin(int(x1, 16))[2:].zfill(8)  # binary padded to 8 bits

    # Sensor health
    if res[0:2] == '00':
        s += "Sensor Health:NORMAL,"
        qry += "'Running', last_detection=%s, battery_status_string="
    elif res[0:2] == '01':
        s += "Sensor Health:BAD,"
        qry += "'Stopped', last_detection=%s, battery_status_string="

    # Battery status
    if res[2:4] == '01':
        s += "LOW BATTERY ALERT:ON,"
        qry += "'Weak', Demolination_status="
    else:
        s += "LOW BATTERY ALERT:OFF,"
        qry += "'Normal', Demolination_status="

    # Disassembled state
    if res[4:6] == '00':
        s += "DISASSEMBLED STATE:OFF"
        qry += "'Normal' WHERE sensor_id=%s"
    else:
        s += "DISASSEMBLED STATE:ON"
        qry += "'Bad' WHERE sensor_id=%s"

    # Execute query
    cursor.execute(qry, (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), devaddr))
    mydb.commit()

    return s


# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    print("Connected with result code " + str(rc))
    client.subscribe("uplink/lora")

def on_message(client, userdata, msg):
    global status1
    try:
        my_json = msg.payload.decode()
        res = json.loads(my_json)
        process(res['data'], res['devaddr'])
        publish(client, status1)
    except Exception as e:
        print("Error in on_message:", e)


# Publish status to MQTT
def publish(client, status1):
    print("Publishing status:", status1)
    time.sleep(2)

    # machine_status for external off , status1 from smoke sensor
    if status1 == "off":
        msg = 'false'
    else:
        msg = 'true'

    result = client.publish(topic, msg)
    if result[0] == 0:
        print(f"Sent `{msg}` to topic `{topic}`")
    else:
        print(f"Failed to send message to topic {topic}")


# Process data
def process(data, devaddr):
    pes_ids = ["EA100201", "EA100202", "EA100203"]
    if devaddr in pes_ids:
        R2 = PES(data, devaddr)
        print("Sensor Data:", R2)


# Main MQTT client setup
client = mqtt.Client()
client.connect("10.3.1.147", 1883, 60)
client.on_connect = on_connect
client.on_message = on_message

time.sleep(2)
client.loop_forever()
