import os, zlib, struct, random

L, G, B1, B2 = chr(60), chr(62), chr(91), chr(93)

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("{L}", L).replace("{G}", G).replace("{B1}", B1).replace("{B2}", B2)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.lstrip("\n"))

def save_grid(path, grid):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = b"".join(b"\x00" + bytes(sum((list(p) for p in row), [])) for row in grid)
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack("!IIBBBBB", 16, 16, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

def draw_art(path, kind, c1):
    grid = [[(0,0,0,0)]*16 for _ in range(16)]
    def px(x, y, col):
        if 0 <= x < 16 and 0 <= y < 16: grid[y][x] = (*col, 255)
    def rect(x1, y1, x2, y2, col):
        for y in range(y1, y2+1):
            for x in range(x1, x2+1): px(x, y, col)
    dark = tuple(max(0, c - 45) for c in c1)
    light = tuple(min(255, c + 45) for c in c1)

    if kind == "tablet":
        rect(3, 1, 12, 14, (45, 50, 60)); rect(4, 2, 11, 13, (75, 80, 90))
        rect(5, 3, 10, 11, c1); rect(6, 4, 9, 6, light); rect(7, 13, 8, 13, (220, 50, 50))
    elif kind == "module":
        rect(3, 3, 12, 12, (25, 100, 45)); rect(4, 4, 11, 11, (40, 145, 65))
        for x in range(4, 12, 2): px(x, 13, (235, 195, 45)); px(x, 2, (235, 195, 45))
        rect(6, 6, 9, 9, c1); rect(7, 7, 8, 8, light)
    elif kind == "book":
        rect(3, 2, 12, 13, (100, 55, 20)); rect(4, 3, 11, 12, (145, 80, 35))
        rect(11, 3, 12, 12, (235, 225, 195)); rect(7, 7, 9, 8, (235, 195, 45))
    elif kind == "essence":
        for y in range(3, 13):
            for x in range(3, 13):
                if (x-7.5)**2 + (y-7.5)**2 < 22: px(x, y, (20, 20, 25) if (x+y)%2==0 else (45, 45, 55))
        rect(6, 6, 9, 9, (110, 110, 125)); rect(7, 7, 8, 8, (210, 210, 225))
    elif kind == "amulet":
        for x in range(5, 11): px(x, 2, (235, 195, 45))
        px(4, 3, (235, 195, 45)); px(11, 3, (235, 195, 45)); px(4, 4, (235, 195, 45)); px(11, 4, (235, 195, 45))
        rect(5, 5, 10, 12, (235, 195, 45)); rect(6, 6, 9, 11, c1); rect(7, 7, 8, 9, light)
    elif kind == "box":
        rect(2, 3, 13, 13, (35, 25, 50)); rect(3, 4, 12, 12, c1); rect(2, 7, 13, 8, (235, 195, 45)); rect(7, 6, 8, 9, (100, 255, 200))
    elif kind == "machine":
        rect(0, 0, 15, 15, (45, 50, 55)); rect(1, 1, 14, 14, (75, 80, 90))
        rect(3, 3, 12, 10, c1); rect(4, 4, 11, 9, light); rect(3, 12, 12, 13, (30, 30, 35))
    elif kind == "stone_ore":
        rnd = random.Random(42)
        for y in range(16):
            for x in range(16):
                v = rnd.randint(110, 135); px(x, y, (v, v, v))
        for cx, cy in [(3,3), (10,3), (6,9), (11,11), (3,12)]:
            rect(cx, cy, cx+2, cy+1, (18, 18, 22)); px(cx+1, cy, (55, 55, 65))
    elif kind == "nether_ore":
        rnd = random.Random(77)
        for y in range(16):
            for x in range(16):
                r = rnd.randint(95, 125); px(x, y, (r, 32, 32))
        for cx, cy in [(3,4), (10,3), (6,10), (11,11), (4,12)]:
            rect(4, 1, 4, 14, (170, 85, 12)); rect(11, 1, 11, 14, (170, 85, 12))
    elif kind == "essence_block":
        rect(0, 0, 15, 15, (18, 18, 22)); rect(1, 1, 14, 14, (42, 42, 50)); rect(2, 2, 13, 13, (25, 25, 30))
        for i in range(3, 13): px(i, i, (85, 85, 100)); px(15-i, i, (85, 85, 100))
        rect(5, 5, 10, 10, (70, 70, 82)); rect(6, 6, 9, 9, (150, 150, 170)); rect(7, 7, 8, 8, (225, 225, 240))
    elif kind == "pole":
        rect(0, 0, 15, 15, (15, 15, 18))
        for y in range(0, 16, 4): rect(0, y, 15, y, (28, 28, 34))
    elif kind == "pumpkin_face":
        rect(0, 0, 15, 15, (180, 95, 15)); rect(1, 1, 14, 14, (215, 115, 20))
        for x in: rect(x, 1, x, 14, (170, 85, 12))
        rect(3, 4, 5, 6, (255, 230, 80)); rect(10, 4, 12, 6, (255, 230, 80))
        rect(3, 10, 12, 12, (255, 230, 80)); px(5, 10, (215, 115, 20)); px(10, 10, (215, 115, 20))
    else:
        rect(0, 0, 15, 15, (30, 30, 35))
    save_grid(path, grid)

w("src/main/java/baubles/api/BaubleType.java", "package baubles.api; public enum BaubleType { AMULET, RING, BELT, TRINKET, HEAD, BODY, CHARM; }")
w("src/main/java/baubles/api/IBauble.java", '''
package baubles.api;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.item.ItemStack;
public interface IBauble {
    BaubleType getBaubleType(ItemStack itemstack);
    default void onWornTick(ItemStack itemstack, EntityLivingBase player) {}
    default void onEquipped(ItemStack itemstack, EntityLivingBase player) {}
    default void onUnequipped(ItemStack itemstack, EntityLivingBase player) {}
    default boolean canEquip(ItemStack itemstack, EntityLivingBase player) { return true; }
    default boolean canUnequip(ItemStack itemstack, EntityLivingBase player) { return true; }
    default boolean willAutoSync(ItemStack itemstack, EntityLivingBase player) { return false; }
}
''')

w("src/main/java/com/omnitech/mod/OmniConfig.java", '''
package com.omnitech.mod;

import net.minecraft.util.text.TextFormatting;
import net.minecraftforge.common.config.Config;
import net.minecraftforge.common.config.ConfigManager;
import net.minecraftforge.fml.client.event.ConfigChangedEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;

@Config(modid = OmniTechMod.MODID, name = "omnitech")
@Mod.EventBusSubscriber(modid = OmniTechMod.MODID)
public class OmniConfig {
    @Config.Comment("Цвет текста активного режима Планшета (AQUA, GREEN, GOLD, LIGHT_PURPLE, RED, YELLOW, WHITE)")
    public static String tabletModeColor = "AQUA";

    @Config.Comment("Радиус достройки Посоха Строителя (4 = плоскость 9x9, 1 = 3x3)")
    @Config.RangeInt(min = 1, max = 12)
    public static int builderRadius = 4;

    @Config.Comment("Радиус притягивания Умного Магнита в блоках")
    @Config.RangeDouble(min = 2.0, max = 32.0)
    public static double magnetRadius = 9.0;

    @Config.Comment("Задержка подбора выброшенных вещей магнитом (в тиках, 20 тиков = 1 сек)")
    @Config.RangeInt(min = 0, max = 200)
    public static int magnetPickupDelay = 30;

    @Config.Comment("Сила ускорения Хроно-Ускорителя за 1 нажатие (в тиках)")
    @Config.RangeInt(min = 20, max = 2000)
    public static int chronoTicks = 200;

    @Config.Comment("Радиус Амулета Подавления криперов в блоках")
    @Config.RangeDouble(min = 4.0, max = 64.0)
    public static double silenceAmuletRadius = 24.0;

    @Config.Comment("Радиус агра Тотема Искажения Душ в блоках")
    @Config.RangeDouble(min = 4.0, max = 64.0)
    public static double scarecrowRadius = 24.0;

    @Config.Comment("Радиус прогрузки Эндер-Якоря в чанках (1 = 3x3 чанка)")
    @Config.RangeInt(min = 0, max = 4)
    public static int chunkLoaderRadius = 1;

    @Config.Comment("Время полного роста 1 цикла в Фито-Инкубаторе (18000 тиков = 15 минут)")
    @Config.RangeInt(min = 20, max = 72000)
    public static int phytoGrowTicks = 18000;

    @Config.Comment("Максимум семян/саженцев в 1 слоте Фито-Инкубатора")
    @Config.RangeInt(min = 1, max = 64)
    public static int phytoMaxSeeds = 16;

    @Config.Comment("Множитель цен в Кулинарном Автомате (1.0 = стандарт)")
    @Config.RangeDouble(min = 0.1, max = 10.0)
    public static double vendorPriceMult = 1.0;

    @Config.Comment({"Убийств мобов для Эссенции с Печатью Разложения I, II, III"})
    public static int decayKillsLvl1 = 10;
    public static int decayKillsLvl2 = 8;
    public static int decayKillsLvl3 = 6;

    @Config.Comment("Минимальное HP моба для срабатывания Печати Разложения")
    public static double decayMinMobHp = 20.0;

    public static TextFormatting getModeColor() {
        try {
            TextFormatting tf = TextFormatting.getValueByName(tabletModeColor.trim().toUpperCase());
            return tf != null ? tf : TextFormatting.AQUA;
        } catch (Exception e) {
            return TextFormatting.AQUA;
        }
    }

    @SubscribeEvent
    public static void onConfigChanged(ConfigChangedEvent.OnConfigChangedEvent event) {
        if (event.getModID().equals(OmniTechMod.MODID)) {
            ConfigManager.sync(OmniTechMod.MODID, Config.Type.INSTANCE);
        }
    }
}
''')
