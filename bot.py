import telebot
from config import *
from logic import *
from io import BytesIO

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    welcome_text = """
    🗺️ *Добро пожаловать в MapBot!* 🗺️

Я помогу тебе работать с городами на карте!

*Доступные команды:*
/show_city [город] - Показать город на карте
/remember_city [город] - Сохранить город
/show_my_cities - Показать все сохраненные города
/distance [город1] [город2] - Расстояние между городами
/help - Помощь

*Пример использования:*
/remember_city Moscow
/show_city Paris
/distance London Berlin
    """
    bot.send_message(message.chat.id, welcome_text, parse_mode='Markdown')

@bot.message_handler(commands=['help'])
def handle_help(message):
    help_text = """
     *Команды бота:* 

/show_city [город] - Показать город на карте
*Пример:* `/show_city Moscow`

/remember_city [город] - Сохранить город в свой список
*Пример:* `/remember_city London`

/show_my_cities - Показать все ваши сохраненные города

/distance [город1] [город2] - Расстояние между городами
*Пример:* `/distance Paris Berlin`

*Совет:* Используйте английские названия городов для лучшего распознавания!
    """
    bot.send_message(message.chat.id, help_text, parse_mode='Markdown')

@bot.message_handler(commands=['show_city'])
def handle_show_city(message):
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.send_message(message.chat.id, "Укажите название города!\nПример: /show_city Moscow")
            return
        
        city_name = " ".join(parts[1:])
        bot.send_message(message.chat.id, f"🔍 Ищу город {city_name}...")
        
        # Получаем координаты
        coordinates = manager.get_coordinates(city_name)
        if not coordinates:
            # Пытаемся найти через API
            city_data = manager.get_or_create_city(city_name)
            if not city_data:
                bot.send_message(message.chat.id, f"Город '{city_name}' не найден!")
                return
            _, city_name, lat, lng = city_data
        else:
            lat, lng = coordinates
        
        # Создаем карту
        map_buffer = manager.draw_city_map(city_name, lat, lng)
        
        caption = f" *{city_name}*\nШирота: {lat:.4f}\nДолгота: {lng:.4f}"
        bot.send_photo(message.chat.id, map_buffer, caption=caption, parse_mode='Markdown')
            
    except Exception as e:
        bot.send_message(message.chat.id, "Произошла ошибка. Попробуйте позже.")
        print(f"Error: {e}")

@bot.message_handler(commands=['remember_city'])
def handle_remember_city(message):
    try:
        parts = message.text.split()
        if len(parts) < 2:
            bot.send_message(message.chat.id, "Укажите название города!\nПример: /remember_city London")
            return
        
        city_name = " ".join(parts[1:])
        user_id = message.chat.id
        
        if manager.add_city(user_id, city_name):
            bot.send_message(message.chat.id, f'Город *{city_name}* успешно сохранен!', parse_mode='Markdown')
        else:
            bot.send_message(message.chat.id, ' Такого города не найдено!')
            
    except Exception as e:
        bot.send_message(message.chat.id, " Произошла ошибка при сохранении города.")
        print(f"Error: {e}")

@bot.message_handler(commands=['show_my_cities'])
def handle_show_visited_cities(message):
    try:
        user_id = message.chat.id
        cities = manager.select_cities(user_id)
        
        if not cities:
            bot.send_message(message.chat.id, "📭 У вас нет сохраненных городов!\nИспользуйте /remember_city чтобы добавить город.")
            return
        
        # Создаем карту
        map_buffer = manager.create_graph(cities)
        
        cities_list = "\n".join([f" {city[0]}" for city in cities])
        caption = f"🗺️ *Ваши сохраненные города:*\n\n{cities_list}\n\nВсего: {len(cities)} городов"
        
        bot.send_photo(message.chat.id, map_buffer, caption=caption, parse_mode='Markdown')
            
    except Exception as e:
        bot.send_message(message.chat.id, " Произошла ошибка при отображении городов.")
        print(f"Error: {e}")

@bot.message_handler(commands=['distance'])
def handle_distance(message):
    try:
        parts = message.text.split()
        if len(parts) < 3:
            bot.send_message(message.chat.id, " Укажите два города!\nПример: /distance Moscow London")
            return
        
        city1 = parts[1]
        city2 = parts[2]
        
        map_buffer, distance = manager.draw_distance(city1, city2)
        
        if map_buffer and distance:
            caption = f"📏 *Расстояние между {city1} и {city2}:* {distance:.1f} км"
            bot.send_photo(message.chat.id, map_buffer, caption=caption, parse_mode='Markdown')
        else:
            bot.send_message(message.chat.id, " Не удалось найти один из городов!")
            
    except Exception as e:
        bot.send_message(message.chat.id, " Произошла ошибка при расчете расстояния.")
        print(f"Error: {e}")

if __name__ == "__main__":
    manager = DB_Map(DATABASE)
    print("Бот запущен...")
    bot.polling()