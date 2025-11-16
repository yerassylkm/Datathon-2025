import google.generativeai as genai
from config import GEMINI_API_KEY

# Настройка API
genai.configure(api_key=GEMINI_API_KEY)

def generate_reply(comment_text: str, company_info: str, lang: str = "russian") -> str:
    """
    Генерация ответа на комментарий с использованием Gemini API
    :param comment_text: текст комментария
    :param company_info: информация о компании (из файла ALTEL/TELE2)
    :param lang: язык ответа ("russian" или "kazakh")
    """
    if lang == "kazakh":
        system_prompt = f"""
        Сіз ALTEL/TELE2 компаниясының қолдау ботысыз. 
        Пайдаланушы пікіріне сыпайы, қысқа жауап беріңіз. 
        Компания туралы ақпаратты пайдаланыңыз: {company_info}.
        Жауап қазақ тілінде болсын.
        """
    else:
        system_prompt = f"""
        Вы — бот поддержки компании ALTEL/TELE2. 
        Дайте вежливый и короткий ответ на комментарий пользователя. 
        Используйте информацию о компании: {company_info}.
        Ответ должен быть на русском языке.
        """

    # Запрос к Gemini
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(f"{system_prompt}\nКомментарий: {comment_text}\nОтвет:")

    return response.text.strip()
