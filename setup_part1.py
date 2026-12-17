import os, zlib, struct, random

L, G, B1, B2 = chr(60), chr(62), chr(91), chr(93)

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("{L}", L).replace("{G}", G).replace("{B1}", B1).replace("{B2}", B2)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.lstrip("\n"))

def write_png(path, grid):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = b"".join(b"\x00" + bytes(sum((list(p) for p in row), [])) for row in grid)
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack("!IIBBBBB", 16, 16, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

def draw_art(path, kind, c1):
    grid = [[(0,0,0,0) for _ in range(16)] for _ in range(16)]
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
        rect(3, 3, 12, 12, (25, 105, 45)); rect(4, 4, 11, 11, (40, 145, 65))
        for x in range(4, 12, 2): px(x, 13, (235, 195, 45)); px(x, 2, (235, 195, 45))
        rect(6, 6, 9, 9, c1); rect(7, 7, 8, 8, light)
    elif kind == "book":
        rect(3, 2, 12, 13, (105, 55, 20)); rect(4, 3, 11, 12, (145, 80, 35))
        rect(11, 3, 12, 12, (235, 225, 195)); rect(7, 7, 9, 8, (235, 195, 45))
    elif kind == "essence":
        for y in range(3, 13):
            for x in range(3, 13):
                if (x-7.5)**2 + (y-7.5)**2 < 22: px(x, y, (25, 25, 30) if (x+y)%2==0 else (50, 48, 58))
        rect(6, 6, 9, 9, (95, 90, 105)); rect(7, 7, 8, 8, (180, 175, 190))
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
                v = rnd.randint(110, 135)
                px(x, y, (v, v, v))
        for cx, cy in [(3,3), (10,3), (6,8), (11,11), (3,12)]:
            rect(cx, cy, cx+2, cy+2, (35, 35, 40)); rect(cx, cy, cx+1, cy+1, (15, 15, 18)); px(cx+2, cy+2, (70, 70, 75))
    elif kind == "nether_ore":
        rnd = random.Random(99)
        for y in range(16):
            for x in range(16):
                r = rnd.randint(95, 125)
                px(x, y, (r, int(r*0.32), int(r*0.32)))
        for cx, cy in [(2,4), (9,2), (6,7), (11,10), (4,12)]:
            rect(cx, cy, cx+2, cy+2, (35, 32, 35)); rect(cx, cy, cx+1, cy+1, (12, 12, 15)); px(cx+2, cy+2, (65, 60, 65))
    elif kind == "essence_block":
        rect(0, 0, 15, 15, (20, 20, 25)); rect(1, 1, 14, 14, (45, 45, 52)); rect(2, 2, 13, 13, (28, 28, 34))
        for i in range(2, 14): px(i, i, (65, 65, 75)); px(15-i, i, (65, 65, 75))
        rect(5, 5, 10, 10, (90, 88, 100)); rect(6, 6, 9, 9, (150, 148, 165)); rect(7, 7, 8, 8, (215, 212, 225))
    elif kind == "pumpkin":
        rect(0, 0, 15, 15, (180, 95, 15)); rect(1, 1, 14, 14, (215, 120, 25))
        for x in:
            for y in range(1, 15): px(x, y, (165, 85, 12))
        rect(3, 5, 5, 7, (255, 230, 80)); rect(10, 5, 12, 7, (255, 230, 80))
        rect(4, 10, 11, 12, (255, 230, 80)); px(6, 10, (180, 95, 15)); px(9, 12, (180, 95, 15))
    else:
        rect(0, 0, 15, 15, dark); rect(1, 1, 14, 14, c1)
        for y in range(2, 14, 3):
            for x in range(2, 14, 3): px(x, y, light); px(x+1, y+1, dark)
    write_png(path, grid)

w("src/main/java/baubles/api/BaubleType.java", '''
package baubles.api;
public enum BaubleType { AMULET, RING, BELT, TRINKET, HEAD, BODY, CHARM; }
''')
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
    @Config.Comment("Цвет текста режима Планшета (AQUA, GREEN, GOLD, LIGHT_PURPLE, RED, YELLOW, WHITE, BLUE, DARK_AQUA)")
    public static String tabletModeColor = "AQUA";

    @Config.Comment("Радиус Посоха Строителя (4 = плоскость 9x9, 1 = 3x3)")
    @Config.RangeInt(min = 1, max = 16)
    public static int builderRadius = 4;

    @Config.Comment("Радиус Умного Магнита в блоках")
    @Config.RangeDouble(min = 1.0, max = 64.0)
    public static double magnetRadius = 9.0;

    @Config.Comment("Задержка подбора выброшенных вещей в тиках (20 тиков = 1 сек)")
    @Config.RangeInt(min = 0, max = 200)
    public static int magnetPickupDelay = 30;

    @Config.Comment("Сила ускорения Хроно-Ускорителя за 1 нажатие (в тиках)")
    @Config.RangeInt(min = 20, max = 5000)
    public static int chronoTicks = 200;

    @Config.Comment("Радиус подавления взрывов криперов Амулетом Подавления")
    @Config.RangeDouble(min = 4.0, max = 128.0)
    public static double silenceAmuletRadius = 24.0;

    @Config.Comment("Включён ли эффект Амулета Подавления")
    public static boolean silenceAmuletEnabled = true;

    @Config.Comment("Радиус агра Тотема Искажения Душ на мобов")
    @Config.RangeDouble(min = 4.0, max = 128.0)
    public static double totemRadius = 24.0;

    @Config.Comment("Радиус прогрузки чанков Эндер-Якорем (1 = 3x3 чанка, 2 = 5x5)")
    @Config.RangeInt(min = 0, max = 4)
    public static int chunkLoaderRadius = 1;

    @Config.Comment("Время полного цикла роста в Фито-Инкубаторе в тиках (18000 = 15 минут)")
    @Config.RangeInt(min = 100, max = 72000)
    public static int phytoGrowTicks = 18000;

    @Config.Comment("Максимум семян/саженцев в одном слоте Фито-Инкубатора")
    @Config.RangeInt(min = 1, max = 64)
    public static int phytoMaxSeeds = 16;

    @Config.Comment("Множитель цен в Кулинарном Автомате (1.0 = стандарт)")
    @Config.RangeDouble(min = 0.25, max = 10.0)
    public static double vendorPriceMultiplier = 1.0;

    @Config.Comment("Убийств мобов для Эссенции с Печатью Разложения I / II / III")
    @Config.RangeInt(min = 1, max = 100)
    public static int decayKillsLvl1 = 10;
    @Config.RangeInt(min = 1, max = 100)
    public static int decayKillsLvl2 = 8;
    @Config.RangeInt(min = 1, max = 100)
    public static int decayKillsLvl3 = 6;

    @Config.Comment("Минимальное здоровье моба для срабатывания Печати Разложения")
    @Config.RangeDouble(min = 1.0, max = 500.0)
    public static double decayMinMobHp = 20.0;

    @Config.Comment("Жилы Адской Руды Иссушения на чанк")
    @Config.RangeInt(min = 0, max = 64)
    public static int netherOreVeins = 12;

    @Config.Comment("Жилы Обычной Руды Иссушения на чанк")
    @Config.RangeInt(min = 0, max = 64)
    public static int overworldOreVeins = 4;

    public static TextFormatting getModeFormatting() {
        try {
            TextFormatting tf = TextFormatting.valueOf(tabletModeColor.trim().toUpperCase());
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

w("src/main/java/com/omnitech/mod/OmniTechMod.java", '''
package com.omnitech.mod;

import com.omnitech.mod.blocks.*;
import com.omnitech.mod.enchant.EnchantmentSealOfDecay;
import com.omnitech.mod.gui.GuiHandler;
import com.omnitech.mod.items.*;
import com.omnitech.mod.net.OmniNetwork;
import com.omnitech.mod.tiles.*;
import com.omnitech.mod.world.WorldGenWitherOre;
import net.minecraft.block.Block;
import net.minecraft.client.renderer.block.model.ModelResourceLocation;
import net.minecraft.creativetab.CreativeTabs;
import net.minecraft.enchantment.Enchantment;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.item.Item;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.item.crafting.IRecipe;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.math.BlockPos;
import net.minecraftforge.client.event.ModelRegistryEvent;
import net.minecraftforge.client.model.ModelLoader;
import net.minecraftforge.common.ForgeChunkManager;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegistryEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.SidedProxy;
import net.minecraftforge.fml.common.event.FMLInitializationEvent;
import net.minecraftforge.fml.common.event.FMLPreInitializationEvent;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.common.network.NetworkRegistry;
import net.minecraftforge.fml.common.registry.GameRegistry;
import net.minecraftforge.fml.relauncher.Side;
import net.minecraftforge.fml.relauncher.SideOnly;
import net.minecraftforge.oredict.ShapedOreRecipe;
import net.minecraftforge.oredict.ShapelessOreRecipe;
import java.util.ArrayList;
import java.util.List;
@Mod(modid = OmniTechMod.MODID, name = OmniTechMod.NAME, version = OmniTechMod.VERSION)
public class OmniTechMod {
public static final String MODID = "omnitech";
public static final String NAME = "OmniTech & Wither Tools";
public static final String VERSION = "2.0";
@Mod.Instance(MODID)
public static OmniTechMod instance;
@SidedProxy(clientSide = "com.omnitech.mod.ClientProxy", serverSide = "com.omnitech.mod.CommonProxy")
public static CommonProxy proxy;
public static final List{L}Item{G} ITEMS = new ArrayList{L}Item{G}();
public static final List{L}Block{G} BLOCKS = new ArrayList{L}Block{G}();
public static final CreativeTabs TAB = new CreativeTabs(MODID) {
@Override public ItemStack getTabIconItem() { return new ItemStack(TABLET); }
};
public static final Item TABLET = new ItemEngineerTablet("engineer_tablet");
public static final Item GUIDE = new ItemGuideBook("guide_book");
public static final Item WITHER_ESSENCE = new ItemBase("wither_essence", "Соберите 4 штуки в сетке 2x2 для Блока Эссенции");
public static final Item SILENCE_AMULET = new ItemSilenceAmulet("silence_amulet");
public static final Item BAUBLE_BOX = new ItemBaubleBox("bauble_box");
public static final Item MOD_REMOTE_GUI = new ItemModule("mod_remote_gui", "remote_gui", "Око Доступа (Удаленный GUI)");
public static final Item MOD_BUILDER = new ItemModule("mod_builder", "builder", "Посох Строителя");
public static final Item MOD_TROWEL = new ItemModule("mod_trowel", "trowel", "Шпатель (Случайная кладка)");
public static final Item MOD_CHRONO = new ItemModule("mod_chrono", "chrono", "Хроно-Ускоритель");
public static final Item MOD_MAGNET = new ItemModule("mod_magnet", "magnet", "Умный Магнит");
public static final Item MOD_ENDER_DUMP = new ItemModule("mod_ender_dump", "ender_dump", "Эндер-Сброс Лута");
public static final Item MOD_XP = new ItemModule("mod_xp", "xp_store", "Сборщик Опыта");
public static final Item MOD_REDSTONE = new ItemModule("mod_redstone", "redstone", "Редстоун-Пульт");
public static final Item MOD_CRAFT = new ItemModule("mod_craft", "craft", "Карманный Верстак");
public static final Block ENDER_ANCHOR = new BlockEnderAnchor("ender_anchor");
public static final Block PHYTO_INCUBATOR = new BlockPhytoIncubator("phyto_incubator");
public static final Block CULINARY_VENDOR = new BlockCulinaryVendor("culinary_vendor");
public static final Block WITHER_ORE = new BlockWitherOre("wither_ore");
public static final Block NETHER_WITHER_ORE = new BlockWitherOre("nether_wither_ore");
public static final Block WITHER_ESSENCE_BLOCK = new BlockBase("wither_essence_block", net.minecraft.block.material.Material.ROCK, 3.0F);
public static final Block IRON_OBSIDIAN = new BlockIronObsidian("iron_obsidian");
public static final Block SOUL_TOTEM = new BlockSoulTotem("soul_totem");
public static final Enchantment SEAL_OF_DECAY = new EnchantmentSealOfDecay();
@Mod.EventHandler
public void preInit(FMLPreInitializationEvent event) {
MinecraftForge.EVENT_BUS.register(this);
MinecraftForge.EVENT_BUS.register(new OmniEventHandler());
NetworkRegistry.INSTANCE.registerGuiHandler(this, new GuiHandler());
OmniNetwork.init();
proxy.preInit();
GameRegistry.registerTileEntity(TileEnderAnchor.class, new ResourceLocation(MODID, "te_anchor"));
GameRegistry.registerTileEntity(TilePhytoIncubator.class, new ResourceLocation(MODID, "te_phyto"));
GameRegistry.registerTileEntity(TileCulinaryVendor.class, new ResourceLocation(MODID, "te_vendor"));
GameRegistry.registerTileEntity(TileSoulTotem.class, new ResourceLocation(MODID, "te_totem"));
GameRegistry.registerWorldGenerator(new WorldGenWitherOre(), 0);
ForgeChunkManager.setForcedChunkLoadingCallback(this, (tickets, world) -{G} {
for (ForgeChunkManager.Ticket ticket : tickets) {
int x = ticket.getModData().getInteger("x");
int y = ticket.getModData().getInteger("y");
int z = ticket.getModData().getInteger("z");
TileEntity te = world.getTileEntity(new BlockPos(x, y, z));
if (te instanceof TileEnderAnchor) ((TileEnderAnchor) te).forceTicket(ticket);
else ForgeChunkManager.releaseTicket(ticket);
}
});
}
@Mod.EventHandler
public void init(FMLInitializationEvent event) {
proxy.init();
}
@SubscribeEvent
public void registerBlocks(RegistryEvent.Register{L}Block{G} event) {
event.getRegistry().registerAll(BLOCKS.toArray(new Block{B1}0{B2}));
}
@SubscribeEvent
public void registerItems(RegistryEvent.Register{L}Item{G} event) {
event.getRegistry().registerAll(ITEMS.toArray(new Item{B1}0{B2}));
for (Block b : BLOCKS) event.getRegistry().register(new ItemBlock(b).setRegistryName(b.getRegistryName()));
}
@SubscribeEvent
public void registerEnchantments(RegistryEvent.Register{L}Enchantment{G} event) {
event.getRegistry().register(SEAL_OF_DECAY);
}
@SubscribeEvent
public void registerRecipes(RegistryEvent.Register{L}IRecipe{G} event) {
addShaped(event, "tablet_base", new ItemStack(TABLET), "IGI", "IRI", "IBI", 'I', "ingotIron", 'G', Blocks.GLASS_PANE, 'R', "dustRedstone", 'B', Blocks.STONE_BUTTON);
event.getRegistry().register(new ShapelessOreRecipe(new ResourceLocation(MODID, "guide_rec"), new ItemStack(GUIDE), Items.BOOK, "nuggetIron", "stickWood").setRegistryName(new ResourceLocation(MODID, "guide_rec")));
addShaped(event, "essence_to_block", new ItemStack(WITHER_ESSENCE_BLOCK), "EE", "EE", 'E', WITHER_ESSENCE);
event.getRegistry().register(new ShapelessOreRecipe(new ResourceLocation(MODID, "block_to_essence"), new ItemStack(WITHER_ESSENCE, 4), WITHER_ESSENCE_BLOCK).setRegistryName(new ResourceLocation(MODID, "block_to_essence")));
addShaped(event, "skull_from_blocks", new ItemStack(Items.SKULL, 1, 1), "BBB", "BBB", "BBB", 'B', WITHER_ESSENCE_BLOCK);
addShaped(event, "m_craft", new ItemStack(MOD_CRAFT), "SWS", "IRI", " S ", 'S', "stickWood", 'W', Blocks.CRAFTING_TABLE, 'I', "ingotIron", 'R', "dustRedstone");
addShaped(event, "m_trowel", new ItemStack(MOD_TROWEL), " I ", "IPI", " S ", 'I', "ingotIron", 'P', Blocks.PISTON, 'S', "stickWood");
addShaped(event, "m_builder", new ItemStack(MOD_BUILDER), "  D", " S ", "SR ", 'D', "gemDiamond", 'S', "stickWood", 'R', "dustRedstone");
addShaped(event, "m_magnet", new ItemStack(MOD_MAGNET), "ILI", "RCR", "I I", 'I', "ingotIron", 'L', "gemLapis", 'R', "dustRedstone", 'C', Items.COMPASS);
addShaped(event, "m_xp", new ItemStack(MOD_XP), "GNG", "EBE", "GRG", 'G', Blocks.GLASS, 'N', "nuggetGold", 'E', "gemEmerald", 'B', Items.BUCKET, 'R', "dustRedstone");
addShaped(event, "m_redstone", new ItemStack(MOD_REDSTONE), " T ", "GEG", " P ", 'T', Blocks.REDSTONE_TORCH, 'G', "ingotGold", 'E', Items.ENDER_PEARL, 'P', Items.REPEATER);
addShaped(event, "m_chrono", new ItemStack(MOD_CHRONO), "GCG", "SDS", "GBG", 'G', "ingotGold", 'C', Items.CLOCK, 'S', "dustGlowstone", 'D', "gemDiamond", 'B', Blocks.REDSTONE_BLOCK);
addShaped(event, "m_dump", new ItemStack(MOD_ENDER_DUMP), "OEO", "RCR", "OGO", 'O', Blocks.OBSIDIAN, 'E', Items.ENDER_PEARL, 'R', "dustRedstone", 'C', Blocks.CHEST, 'G', "ingotGold");
addShaped(event, "m_gui", new ItemStack(MOD_REMOTE_GUI), "GDG", "RER", "ICI", 'G', Blocks.GLASS_PANE, 'D', "gemDiamond", 'R', "ingotGold", 'E', Items.ENDER_EYE, 'I', "dustRedstone", 'C', Items.COMPARATOR);
event.getRegistry().register(new RecipeUpgradeTablet().setRegistryName(new ResourceLocation(MODID, "upgrade_tablet")));
addShaped(event, "silence_rec", new ItemStack(SILENCE_AMULET), "SNS", "EGI", " W ", 'S', Items.STRING, 'N', "nuggetGold", 'E', WITHER_ESSENCE_BLOCK, 'G', Items.GUNPOWDER, 'I', "ingotIron", 'W', Blocks.WOOL);
addShaped(event, "bbox_rec", new ItemStack(BAUBLE_BOX), "GLG", "ECE", "GLG", 'G', "ingotGold", 'L', Items.LEATHER, 'E', Items.ENDER_PEARL, 'C', Blocks.ENDER_CHEST);
addShaped(event, "anchor_rec", new ItemStack(ENDER_ANCHOR), "OEO", "GCG", "OAO", 'O', Blocks.OBSIDIAN, 'E', Items.ENDER_EYE, 'G', "ingotGold", 'C', Blocks.ENDER_CHEST, 'A', "blockIron");
addShaped(event, "phyto_rec", new ItemStack(PHYTO_INCUBATOR), "DND", "SOS", "ECE", 'D', "blockDiamond", 'N', Items.NETHER_STAR, 'S', "dustGlowstone", 'O', Blocks.OBSERVER, 'E', Blocks.OBSIDIAN, 'C', Blocks.ENDER_CHEST);
addShaped(event, "vendor_rec", new ItemStack(CULINARY_VENDOR), "IGI", "DAD", "OCO", 'I', "blockIron", 'G', Blocks.GLASS, 'D', Blocks.DISPENSER, 'A', Items.GOLDEN_APPLE, 'O', Blocks.OBSIDIAN, 'C', Blocks.ENDER_CHEST);
addShaped(event, "iron_obs_rec", new ItemStack(IRON_OBSIDIAN, 8), "IBI", "BDB", "IBI", 'I', "blockIron", 'B', WITHER_ESSENCE_BLOCK, 'D', "blockDiamond");
addShaped(event, "totem_rec", new ItemStack(SOUL_TOTEM), " P ", "BEB", " I ", 'P', Blocks.LIT_PUMPKIN, 'B', WITHER_ESSENCE_BLOCK, 'E', Items.ENDER_EYE, 'I', "blockIron");
}
private void addShaped(RegistryEvent.Register{L}IRecipe{G} event, String name, ItemStack out, Object... params) {
ResourceLocation loc = new ResourceLocation(MODID, name);
event.getRegistry().register(new ShapedOreRecipe(loc, out, params).setRegistryName(loc));
}
@SideOnly(Side.CLIENT)
@SubscribeEvent
public void registerModels(ModelRegistryEvent event) {
for (Item item : ITEMS) ModelLoader.setCustomModelResourceLocation(item, 0, new ModelResourceLocation(item.getRegistryName(), "inventory"));
for (Block block : BLOCKS) ModelLoader.setCustomModelResourceLocation(Item.getItemFromBlock(block), 0, new ModelResourceLocation(block.getRegistryName(), "inventory"));
}
}
''')
