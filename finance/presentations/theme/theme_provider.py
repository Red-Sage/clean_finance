from .green_palette import GREEN_PALETTE
from .blue_palette import BLUE_PALETTE
from .indigo_palette import INDIGO_PALETTE


from .palette_registry import palettes

class ThemeProvider:
    def __init__(self, theme_name="blue"):
        self.palette = palettes.get(theme_name, palettes["blue"])
        self.role_map = self._get_role_map(theme_name)

    def _get_role_map(self, theme_name):
        if theme_name == "indigo":
            return {
                "forecast": "Electric Indigo",
                "actual": "Graphite Gray",
                "trend": "Cerulean Blue",
                "seasonality": "Butter Yellow",
                "residual": "Coral Punch",
                "uncertainty": "Mist Silver",
                "background": "Lavender Mist",
            }
        elif theme_name == "green":
            return {
                "forecast": "Jade Green",
                "actual": "Graphite Gray",
                "trend": "Royal Purple",
                "seasonality": "Golden Amber",
                "residual": "Punch Red",
                "uncertainty": "Cloud Silver",
                "background": "Soft Citron",
            }
        elif theme_name == "blue":
            return {
                "forecast": "Vivid Azure",
                "actual": "Graphite Gray",
                "trend": "Royal Purple",
                "seasonality": "Citrus Orange",
                "residual": "Coral Punch",
                "uncertainty": "Powder Blue",
                "background": "Mist Silver",
            }
        else:
            return {
                "forecast": self.palette.keys()[0],
                "actual": self.palette.keys()[1],
                "trend": self.palette.keys()[2],
                "seasonality": self.palette.keys()[3],
                "residual": self.palette.keys()[4],
                "uncertainty": self.palette.keys()[5],
                "background": self.palette.keys()[6],
            }

    def get_color(self, role):
        color_name = self.role_map.get(role)
        return self.palette.get(color_name, "#000000")  # fallback to black
    
    def __getitem__(self, key):
        return self.palette.get(key, "#000000")  # fallback to black)
    
    def __str__(self):
        return f"ThemeProvider(theme={self.palette})"
    
    def __repr__(self):
        return self.__str__()
