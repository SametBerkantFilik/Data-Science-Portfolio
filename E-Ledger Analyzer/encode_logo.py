import base64

with open("C:/Users/medbu/OneDrive/Masaüstü/edefter_analiz/pro_master_ui/assets/logo.png", "rb") as image_file:
    encoded_string = base64.b64encode(image_file.read()).decode("utf-8")
    print(encoded_string)
