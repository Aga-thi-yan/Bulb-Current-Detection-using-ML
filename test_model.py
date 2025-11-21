import numpy as np
import tensorflow.lite as tflite  # use 'import tensorflow.lite as tflite' if using full TensorFlow

# Load the model
interpreter = tflite.Interpreter(model_path="bulb_multiclass_model.tflite")
interpreter.allocate_tensors()

# Get input/output details
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# 🔢 Example ADC input (replace with real-time value)
adc_value = 15  # try other values like 210.0, 390.0 etc.

# Format input (assuming model was trained on [value])
input_data = np.array([[adc_value]], dtype=np.float32)
interpreter.set_tensor(input_details[0]['index'], input_data)

# Run inference
interpreter.invoke()

# Get the prediction
output_data = interpreter.get_tensor(output_details[0]['index'])
predicted_class = np.argmax(output_data)

# Define your labels (same as training)
labels = ["off", "40w", "60w", "bothbulb"]

print(f"🔎 ADC: {adc_value}")
print(f"💡 Predicted: {labels[predicted_class]}")
