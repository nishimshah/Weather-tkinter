import tkinter as tk
from tkinter import ttk, messagebox
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd

class WeatherComparisonApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Comparison Tool")
        
        # Initialize data storage
        self.weather_data = []
        self.current_figure = None
        
        # Create GUI elements
        self.create_widgets()
        
    def create_widgets(self):
        # API Key Section
        api_frame = ttk.Frame(self.root, padding=10)
        api_frame.pack(fill=tk.X)
        
        ttk.Label(api_frame, text="OpenWeather API Key:").pack(side=tk.LEFT)
        self.api_key_entry = ttk.Entry(api_frame, width=40)
        self.api_key_entry.pack(side=tk.LEFT, padx=10)
        
        # City Input Section
        input_frame = ttk.Frame(self.root, padding=10)
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Enter City:").pack(side=tk.LEFT)
        self.city_entry = ttk.Entry(input_frame, width=30)
        self.city_entry.pack(side=tk.LEFT, padx=10)
        self.city_entry.bind("<Return>", lambda event: self.add_city())
        
        ttk.Button(input_frame, text="Add City", command=self.add_city).pack(side=tk.LEFT)
        ttk.Button(input_frame, text="Finish", command=self.show_summary).pack(side=tk.LEFT, padx=10)
        
        # Plot Canvas
        self.plot_frame = ttk.Frame(self.root)
        self.plot_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status Label
        self.status_label = ttk.Label(self.root, text="", foreground="red")
        self.status_label.pack(fill=tk.X, padx=10, pady=5)
        
    def add_city(self):
        city = self.city_entry.get().strip()
        api_key = self.api_key_entry.get().strip()
        
        if not api_key:
            self.show_error("Please enter your API key first!")
            return
            
        if not city:
            self.show_error("Please enter a city name!")
            return
            
        weather = self.get_weather_data(api_key, city)
        if weather:
            self.weather_data.append(weather)
            self.city_entry.delete(0, tk.END)
            self.update_plots()
            
    def get_weather_data(self, api_key, city):
        base_url = "http://api.openweathermap.org/data/2.5/weather"
        try:
            params = {
                'q': city,
                'appid': api_key,
                'units': 'metric'
            }
            response = requests.get(base_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            return {
                'City': city,
                'Temperature (°C)': data['main']['temp'],
                'Humidity (%)': data['main']['humidity'],
                'Wind Speed (m/s)': data['wind']['speed'],
                'Weather Condition': data['weather'][0]['main']
            }
        except Exception as e:
            self.show_error(f"Error fetching data for {city}: {str(e)}")
            return None
            
    def update_plots(self):
        # Clear previous figure
        if self.current_figure:
            for widget in self.plot_frame.winfo_children():
                widget.destroy()
                
        # Create new figure
        fig = plt.Figure(figsize=(12, 10))
        axs = fig.subplots(3, 1)
        
        # Extract data
        df = pd.DataFrame(self.weather_data)
        cities = df['City']
        
        # Plot temperature
        axs[0].bar(cities, df['Temperature (°C)'], color='skyblue')
        axs[0].set_title('Temperature Comparison')
        axs[0].set_ylabel('°C')
        
        # Plot humidity
        axs[1].bar(cities, df['Humidity (%)'], color='lightgreen')
        axs[1].set_title('Humidity Comparison')
        axs[1].set_ylabel('%')
        
        # Plot wind speed
        axs[2].bar(cities, df['Wind Speed (m/s)'], color='salmon')
        axs[2].set_title('Wind Speed Comparison')
        axs[2].set_ylabel('m/s')
        
        fig.tight_layout(pad=3.0)
        
        # Embed plot in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.current_figure = fig
        
    def show_summary(self):
        if not self.weather_data:
            self.show_error("No data to summarize!")
            return
            
        summary_window = tk.Toplevel(self.root)
        summary_window.title("Weather Summary")
        
        df = pd.DataFrame(self.weather_data)
        columns = ['City', 'Temperature (°C)', 'Humidity (%)', 
                 'Wind Speed (m/s)', 'Weather Condition']
        
        tree = ttk.Treeview(summary_window, columns=columns, show='headings')
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)
            
        for _, row in df.iterrows():
            tree.insert('', tk.END, values=tuple(row[col] for col in columns))
            
        scrollbar = ttk.Scrollbar(summary_window, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def show_error(self, message):
        self.status_label.config(text=message)
        self.root.after(5000, lambda: self.status_label.config(text=""))
        
if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherComparisonApp(root)
    root.mainloop()