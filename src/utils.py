# ============================================================================
# utils.py - Yardımcı Fonksiyonlar
# ============================================================================
# PyInstaller ile paketlendiğinde dosya yollarını doğru çözmek için
# ve diğer yardımcı işlevler için kullanılır.
# ============================================================================

import sys
import os


def resource_path(relative_path):
    """
    Kaynak dosyaların mutlak yolunu döndürür.
    
    PyInstaller ile paketlendiğinde, dosyalar geçici bir klasöre
    (_MEIPASS) çıkartılır. Bu fonksiyon hem geliştirme hem de
    paketlenmiş ortamda doğru yolu döndürür.
    
    Args:
        relative_path (str): Proje kök dizinine göre göreceli yol
        
    Returns:
        str: Dosyanın mutlak yolu
    """
    try:
        # PyInstaller geçici klasör yolu
        base_path = sys._MEIPASS
    except AttributeError:
        # Geliştirme ortamında çalışıyoruz
        base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    
    return os.path.join(base_path, relative_path)


def clamp(value, min_val, max_val):
    """
    Bir değeri belirli aralıkta sınırlar.
    
    Args:
        value: Sınırlanacak değer
        min_val: Minimum değer
        max_val: Maksimum değer
        
    Returns:
        Sınırlanmış değer
    """
    return max(min_val, min(value, max_val))


def lerp(a, b, t):
    """
    İki değer arasında doğrusal interpolasyon yapar.
    
    Args:
        a: Başlangıç değeri
        b: Bitiş değeri
        t: İnterpolasyon katsayısı (0.0 - 1.0)
        
    Returns:
        İnterpolasyon sonucu
    """
    return a + (b - a) * t
