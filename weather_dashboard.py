import tkinter as tk
from tkinter import ttk, messagebox
import requests
from datetime import datetime
import threading
class WeatherDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("🌤️ Weather Dashboard")
        self.root.geometry("800x700")
        self.root.configure(bg='#fcfcf9')
        self.API_KEY = "https://api.open-meteo.com/v1/forecast?latitude=20.27&longitude=85.84&current_weather=true"
        self.BASE_URL = "https://api.openweathermap.org/data/2.5"
        self.weather_icons = {
            'clear sky': '☀️',
            'few clouds': '🌤️',
            'scattered clouds': '⛅',
            'broken clouds': '☁️',
            'overcast clouds': '☁️',
            'shower rain': '🌧️',
            'rain': '🌧️',
            'light rain': '🌦️',
            'thunderstorm': '⛈️',
            'snow': '❄️',
            'mist': '🌫️',
            'fog': '🌫️',
            'haze': '🌫️'
        }
        self.create_widgets()
    def create_widgets(self):
        title_label = tk.Label(
            self.root,
            text="🌤️ Weather Dashboard",
            font=('Arial', 28, 'bold'),
            bg='#fcfcf9',
            fg='#13343b'
        )
        title_label.pack(pady=20)
        search_frame = tk.Frame(self.root, bg='#fffffd', relief=tk.RAISED, bd=1)
        search_frame.pack(pady=10, padx=20, fill=tk.X)
        tk.Label(
            search_frame,
            text="Enter City:",
            font=('Arial', 12),
            bg='#fffffd'
        ).pack(side=tk.LEFT, padx=10, pady=15)
        
        self.city_entry = tk.Entry(
            search_frame,
            font=('Arial', 12),
            width=30
        )
        self.city_entry.pack(side=tk.LEFT, padx=5, pady=15)
        self.city_entry.insert(0, "Bhubaneswar")
        self.city_entry.bind('<Return>', lambda e: self.search_weather())
        search_btn = tk.Button(
            search_frame,
            text="Search",
            font=('Arial', 12, 'bold'),
            bg='#21808d',
            fg='white',
            command=self.search_weather,
            cursor='hand2',
            padx=20,
            pady=5
        )
        search_btn.pack(side=tk.LEFT, padx=10, pady=15)
        self.main_frame = tk.Frame(self.root, bg='#fffffd', relief=tk.RAISED, bd=1)
        self.main_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        self.city_label = tk.Label(
            self.main_frame,
            text="",
            font=('Arial', 24, 'bold'),
            bg='#fffffd',
            fg='#13343b'
        )
        self.city_label.pack(pady=10)
        self.icon_label = tk.Label(
            self.main_frame,
            text="",
            font=('Arial', 60),
            bg='#fffffd'
        )
        self.icon_label.pack(pady=5)
        self.temp_label = tk.Label(
            self.main_frame,
            text="",
            font=('Arial', 48, 'bold'),
            bg='#fffffd',
            fg='#13343b'
        )
        self.temp_label.pack(pady=5)
        self.desc_label = tk.Label(
            self.main_frame,
            text="",
            font=('Arial', 16),
            bg='#fffffd',
            fg='#626c71'
        )
        self.desc_label.pack(pady=5)
        details_frame = tk.Frame(self.main_frame, bg='#fffffd')
        details_frame.pack(pady=20, padx=40, fill=tk.X)
        self.feels_like_label = self.create_detail_widget(details_frame, "Feels Like", 0, 0)
        self.humidity_label = self.create_detail_widget(details_frame, "Humidity", 0, 1)
        self.wind_label = self.create_detail_widget(details_frame, "Wind Speed", 1, 0)
        self.pressure_label = self.create_detail_widget(details_frame, "Pressure", 1, 1)
    def create_detail_widget(self, parent, label_text, row, col):
        frame = tk.Frame(parent, bg='#fffffd')
        frame.grid(row=row, column=col, padx=20, pady=10, sticky='w')
        tk.Label(
            frame,
            text=label_text,
            font=('Arial', 10),
            bg='#fffffd',
            fg='#626c71'
        ).pack(anchor='w')
        value_label = tk.Label(
            frame,
            text="--",
            font=('Arial', 18, 'bold'),
            bg='#fffffd',
            fg='#13343b'
        )
        value_label.pack(anchor='w')
        return value_label
    def get_weather_icon(self, description):
        lower = description.lower()
        for key, icon in self.weather_icons.items():
            if key in lower:
                return icon
        return '🌤️'
    def search_weather(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showerror("Error", "Please enter a city name")
            return
        thread = threading.Thread(target=self.fetch_weather, args=(city,))
        thread.daemon = True
        thread.start()
    def fetch_weather(self, city):
        try:
            url = f"{self.BASE_URL}/weather?q={city}&appid={self.API_KEY}&units=metric"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 404:
                self.root.after(0, lambda: messagebox.showerror(
                    "Error",
                    "City not found. Please check the spelling and try again."
                ))
                return
            elif response.status_code == 401:
                self.root.after(0, lambda: messagebox.showerror(
                    "Error",
                    "Invalid API key. Please check your API key."
                ))
                return
            response.raise_for_status()
            data = response.json()
            self.root.after(0, lambda: self.display_weather(data))
        except requests.exceptions.Timeout:
            self.root.after(0, lambda: messagebox.showerror(
                "Error",
                "Request timed out. Please check your internet connection."
            ))
        except requests.exceptions.RequestException as e:
            self.root.after(0, lambda: messagebox.showerror(
                "Error",
                f"Failed to fetch weather data: {str(e)}"
            ))
    def display_weather(self, data):
        city_name = f"{data['name']}, {data['sys']['country']}"
        self.city_label.config(text=city_name)
        description = data['weather'][0]['description']
        icon = self.get_weather_icon(description)
        self.icon_label.config(text=icon)
        temp = round(data['main']['temp'])
        self.temp_label.config(text=f"{temp}°C")
        self.desc_label.config(text=description.title())
        feels_like = round(data['main']['feels_like'])
        self.feels_like_label.config(text=f"{feels_like}°C")
        humidity = data['main']['humidity']
        self.humidity_label.config(text=f"{humidity}%")
        wind_speed = data['wind']['speed']
        self.wind_label.config(text=f"{wind_speed} m/s")
        pressure = data['main']['pressure']
        self.pressure_label.config(text=f"{pressure} hPa")
def main():
    root = tk.Tk()
    app = WeatherDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()
