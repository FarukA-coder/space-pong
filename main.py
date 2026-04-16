# ============================================================================
# main.py - Giriş Noktası (Entry Point)
# ============================================================================
# Masa Tenisi Oyunu - Nesne Tabanlı Programlama Projesi
#
# Bu dosya, uygulamanın başlangıç noktasıdır.
# Game nesnesini oluşturur ve oyun döngüsünü başlatır.
#
# Kullanılan OOP Prensipleri:
#   - Sınıf (Class) yapıları
#   - Kapsülleme (Encapsulation)
#   - Kalıtım (Inheritance)
#   - Çok Biçimlilik (Polymorphism)
#   - Soyutlama (Abstraction)
# ============================================================================

from src.game import Game


def main():
    """
    Uygulamayı başlatır.
    
    Game sınıfı, OOP prensiplerini kullanarak tüm oyun yaşam
    döngüsünü kapsüller. Dışarıdan yalnızca run() metodu çağrılır.
    """
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
