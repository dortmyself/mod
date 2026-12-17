import os, zlib, struct

L, G, B1, B2 = chr(60), chr(62), chr(91), chr(93)

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = text.replace("{L}", L).replace("{G}", G).replace("{B1}", B1).replace("{B2}", B2)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.lstrip("\n"))

def png(path, r, g, b):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = b"".join(b"\x00" + bytes([r, g, b, 255]*16) for _ in range(16))
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack("!IIBBBBB", 16, 16, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

w("src/main/java/com/omnitech/mod/OmniTechMod.java", '''
package com.omnitech.mod;

import com.omnitech.mod.blocks.*;
import com.omnitech.mod.enchant.EnchantmentSealOfDecay;
import com.omnitech.mod.gui.GuiHandler;
import com.omnitech.mod.items.*;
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
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.client.event.ModelRegistryEvent;
import net.minecraftforge.client.model.ModelLoader;
import net.minecraftforge.common.ForgeChunkManager;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegistryEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.event.FMLPreInitializationEvent;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.common.network.NetworkRegistry;
import net.minecraftforge.fml.common.registry.GameRegistry;
import net.minecraftforge.fml.relauncher.Side;
import net.minecraftforge.fml.relauncher.SideOnly;
import net.minecraftforge.oredict.ShapedOreRecipe;
import java.util.ArrayList;
import java.util.List;

@Mod(modid = OmniTechMod.MODID, name = OmniTechMod.NAME, version = OmniTechMod.VERSION)
public class OmniTechMod {
    public static final String MODID = "omnitech";
    public static final String NAME = "OmniTech & Wither Tools";
    public static final String VERSION = "1.0";

    @Mod.Instance(MODID)
    public static OmniTechMod instance;

    public static final List{L}Item{G} ITEMS = new ArrayList{L}Item{G}();
    public static final List{L}Block{G} BLOCKS = new ArrayList{L}Block{G}();

    public static final CreativeTabs TAB = new CreativeTabs(MODID) {
        @Override public ItemStack getTabIconItem() { return new ItemStack(TABLET); }
    };

    public static final Item TABLET = new ItemEngineerTablet("engineer_tablet");
    public static final Item GUIDE = new ItemGuideBook("guide_book");
    public static final Item WITHER_ESSENCE = new ItemBase("wither_essence", "Соберите 9 штук в верстаке для Черепа Визер-Скелета");
    public static final Item SILENCE_AMULET = new ItemSilenceAmulet("silence_amulet");
    public static final Item BAUBLE_BOX = new ItemBaubleBox("bauble_box");

    public static final Item MOD_REMOTE_GUI = new ItemModule("mod_remote_gui", "remote_gui", "Око Доступа (Удаленный GUI)");
    public static final Item MOD_BUILDER = new ItemModule("mod_builder", "builder", "Посох Строителя (3x3)");
    public static final Item MOD_TROWEL = new ItemModule("mod_trowel", "trowel", "Шпатель (Случайная кладка)");
    public static final Item MOD_CHRONO = new ItemModule("mod_chrono", "chrono", "Хроно-Ускоритель (x10)");
    public static final Item MOD_MAGNET = new ItemModule("mod_magnet", "magnet", "Умный Магнит");
    public static final Item MOD_ENDER_DUMP = new ItemModule("mod_ender_dump", "ender_dump", "Эндер-Сброс Лута");
    public static final Item MOD_XP = new ItemModule("mod_xp", "xp_store", "Сборщик Опыта");
    public static final Item MOD_REDSTONE = new ItemModule("mod_redstone", "redstone", "Редстоун-Пульт");
    public static final Item MOD_CRAFT = new ItemModule("mod_craft", "craft", "Карманный Верстак");

    public static final Block ENDER_ANCHOR = new BlockEnderAnchor("ender_anchor");
    public static final Block PHYTO_INCUBATOR = new BlockPhytoIncubator("phyto_incubator");
    public static final Block CULINARY_VENDOR = new BlockCulinaryVendor("culinary_vendor");
    public static final Block WITHER_ORE = new BlockWitherOre("wither_ore");
    public static final Block WITHER_CAGE = new BlockWitherCage("wither_cage");
    public static final Block SCARECROW = new BlockScarecrow("grim_scarecrow");

    public static final Enchantment SEAL_OF_DECAY = new EnchantmentSealOfDecay();

    @Mod.EventHandler
    public void preInit(FMLPreInitializationEvent event) {
        MinecraftForge.EVENT_BUS.register(this);
        MinecraftForge.EVENT_BUS.register(new OmniEventHandler());
        NetworkRegistry.INSTANCE.registerGuiHandler(this, new GuiHandler());

        GameRegistry.registerTileEntity(TileEnderAnchor.class, new ResourceLocation(MODID, "te_anchor"));
        GameRegistry.registerTileEntity(TilePhytoIncubator.class, new ResourceLocation(MODID, "te_phyto"));
        GameRegistry.registerTileEntity(TileCulinaryVendor.class, new ResourceLocation(MODID, "te_vendor"));
        GameRegistry.registerTileEntity(TileScarecrow.class, new ResourceLocation(MODID, "te_scarecrow"));

        GameRegistry.registerWorldGenerator(new WorldGenWitherOre(), 0);
        ForgeChunkManager.setForcedChunkLoadingCallback(this, (tickets, world) -{G} {});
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
        addShaped(event, "guide_rec", new ItemStack(GUIDE), "IR", 'I', "ingotIron", 'R', Items.BOOK);
        addShaped(event, "skull_from_essence", new ItemStack(Items.SKULL, 1, 1), "EEE", "EEE", "EEE", 'E', WITHER_ESSENCE);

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

        addShaped(event, "silence_rec", new ItemStack(SILENCE_AMULET), "SNS", "EGI", " W ", 'S', Items.STRING, 'N', "nuggetGold", 'E', WITHER_ESSENCE, 'G', Items.GUNPOWDER, 'I', "ingotIron", 'W', Blocks.WOOL);
        addShaped(event, "bbox_rec", new ItemStack(BAUBLE_BOX), "GLG", "ECE", "GLG", 'G', "ingotGold", 'L', Items.LEATHER, 'E', Items.ENDER_PEARL, 'C', Blocks.ENDER_CHEST);
        addShaped(event, "anchor_rec", new ItemStack(ENDER_ANCHOR), "OEO", "GCG", "OAO", 'O', Blocks.OBSIDIAN, 'E', Items.ENDER_EYE, 'G', "ingotGold", 'C', Blocks.ENDER_CHEST, 'A', "blockIron");
        addShaped(event, "phyto_rec", new ItemStack(PHYTO_INCUBATOR), "DND", "SOS", "ECE", 'D', "blockDiamond", 'N', Items.NETHER_STAR, 'S', "dustGlowstone", 'O', Blocks.OBSERVER, 'E', Blocks.OBSIDIAN, 'C', Blocks.ENDER_CHEST);
        addShaped(event, "vendor_rec", new ItemStack(CULINARY_VENDOR), "IGI", "DAD", "OCO", 'I', "blockIron", 'G', Blocks.GLASS, 'D', Blocks.DISPENSER, 'A', Items.GOLDEN_APPLE, 'O', Blocks.OBSIDIAN, 'C', Blocks.ENDER_CHEST);
        addShaped(event, "cage_rec", new ItemStack(WITHER_CAGE, 16), "OEO", "BIB", "OEO", 'O', Blocks.OBSIDIAN, 'E', WITHER_ESSENCE, 'B', Blocks.IRON_BARS, 'I', "ingotIron");
        addShaped(event, "scarecrow_rec", new ItemStack(SCARECROW), " P ", "EHE", " F ", 'P', Blocks.LIT_PUMPKIN, 'E', WITHER_ESSENCE, 'H', Blocks.HAY_BLOCK, 'F', Blocks.OAK_FENCE);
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
w("src/main/java/com/omnitech/mod/items/ItemBase.java", '''
package com.omnitech.mod.items;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.util.ResourceLocation;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.world.World;
import javax.annotation.Nullable;
import java.util.List;
public class ItemBase extends Item {
private final String desc;
public ItemBase(String name, String desc) {
this.desc = desc;
setRegistryName(new ResourceLocation(OmniTechMod.MODID, name));
setUnlocalizedName(OmniTechMod.MODID + "." + name);
setCreativeTab(OmniTechMod.TAB);
OmniTechMod.ITEMS.add(this);
}
@Override
public void addInformation(ItemStack stack, @Nullable World world, List{L}String{G} tooltip, ITooltipFlag flag) {
if (desc != null && !desc.isEmpty()) tooltip.add(TextFormatting.GRAY + desc);
}
}
''')
w("src/main/java/com/omnitech/mod/items/ItemModule.java", '''
package com.omnitech.mod.items;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.item.ItemStack;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.world.World;
import javax.annotation.Nullable;
import java.util.List;
public class ItemModule extends ItemBase {
public final String moduleKey;
public final String moduleTitle;
public ItemModule(String name, String key, String title) {
super(name, "");
this.moduleKey = key;
this.moduleTitle = title;
setMaxStackSize(1);
}
@Override
public void addInformation(ItemStack stack, @Nullable World world, List{L}String{G} tooltip, ITooltipFlag flag) {
tooltip.add(TextFormatting.AQUA + "Плата: " + TextFormatting.WHITE + moduleTitle);
tooltip.add(TextFormatting.GRAY + "Совмести с Планшетом на верстаке.");
}
}
''')
w("src/main/java/com/omnitech/mod/items/RecipeUpgradeTablet.java", '''
package com.omnitech.mod.items;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.inventory.InventoryCrafting;
import net.minecraft.item.ItemStack;
import net.minecraft.item.crafting.IRecipe;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.nbt.NBTTagList;
import net.minecraft.nbt.NBTTagString;
import net.minecraft.world.World;
import net.minecraftforge.registries.IForgeRegistryEntry;
public class RecipeUpgradeTablet extends IForgeRegistryEntry.Impl{L}IRecipe{G} implements IRecipe {
@Override
public boolean matches(InventoryCrafting inv, World world) {
ItemStack tablet = ItemStack.EMPTY;
ItemStack mod = ItemStack.EMPTY;
for (int i = 0; i {L} inv.getSizeInventory(); i++) {
ItemStack s = inv.getStackInSlot(i);
if (s.isEmpty()) continue;
if (s.getItem() == OmniTechMod.TABLET) {
if (!tablet.isEmpty()) return false;
tablet = s;
} else if (s.getItem() instanceof ItemModule) {
if (!mod.isEmpty()) return false;
mod = s;
} else return false;
}
if (tablet.isEmpty() || mod.isEmpty()) return false;
return !ItemEngineerTablet.hasModule(tablet, ((ItemModule) mod.getItem()).moduleKey);
}
@Override
public ItemStack getCraftingResult(InventoryCrafting inv) {
ItemStack tablet = ItemStack.EMPTY;
ItemModule mod = null;
for (int i = 0; i {L} inv.getSizeInventory(); i++) {
ItemStack s = inv.getStackInSlot(i);
if (s.getItem() == OmniTechMod.TABLET) tablet = s.copy();
else if (s.getItem() instanceof ItemModule) mod = (ItemModule) s.getItem();
}
if (tablet.isEmpty() || mod == null) return ItemStack.EMPTY;
NBTTagCompound nbt = tablet.hasTagCompound() ? tablet.getTagCompound() : new NBTTagCompound();
NBTTagList list = nbt.getTagList("Modules", 8);
list.appendTag(new NBTTagString(mod.moduleKey));
nbt.setTag("Modules", list);
if (!nbt.hasKey("ActiveIdx")) nbt.setInteger("ActiveIdx", 0);
tablet.setTagCompound(nbt);
return tablet;
}
@Override public boolean canFit(int w, int h) { return w * h {G} 1; }
@Override public ItemStack getRecipeOutput() { return new ItemStack(OmniTechMod.TABLET); }
}
''')
w("src/main/java/com/omnitech/mod/items/ItemEngineerTablet.java", '''
package com.omnitech.mod.items;
import com.omnitech.mod.OmniTechMod;
import com.omnitech.mod.gui.GuiHandler;
import net.minecraft.block.Block;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.gui.GuiScreen;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.entity.Entity;
import net.minecraft.entity.item.EntityItem;
import net.minecraft.entity.item.EntityXPOrb;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.SoundEvents;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.nbt.NBTTagList;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.*;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.util.text.TextFormatting;
import net.minecraft.world.World;
import net.minecraftforge.common.DimensionManager;
import net.minecraftforge.items.CapabilityItemHandler;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.ItemHandlerHelper;
import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
public class ItemEngineerTablet extends ItemBase {
public ItemEngineerTablet(String name) { super(name, ""); setMaxStackSize(1); }
public static List{L}String{G} getModules(ItemStack stack) {
List{L}String{G} res = new ArrayList{L}String{G}();
if (stack.hasTagCompound() && stack.getTagCompound().hasKey("Modules")) {
NBTTagList list = stack.getTagCompound().getTagList("Modules", 8);
for (int i = 0; i {L} list.tagCount(); i++) res.add(list.getStringTagAt(i));
}
return res;
}
public static boolean hasModule(ItemStack stack, String key) { return getModules(stack).contains(key); }
public static String getActiveModule(ItemStack stack) {
List{L}String{G} mods = getModules(stack);
if (mods.isEmpty()) return "";
return mods.get(stack.getTagCompound().getInteger("ActiveIdx") % mods.size());
}
private String getTitle(String key) {
switch (key) {
case "remote_gui": return "Око Доступа (GUI)";
case "builder": return "Посох Строителя (3x3)";
case "trowel": return "Шпатель (Случайная кладка)";
case "chrono": return "Хроно-Ускоритель";
case "magnet": return "Умный Магнит";
case "ender_dump": return "Эндер-Сброс Лута";
case "xp_store": return "Сборщик Опыта";
case "redstone": return "Редстоун-Пульт";
case "craft": return "Карманный Верстак";
default: return key;
}
}
@Override
public void onUpdate(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
if (world.isRemote || !(entity instanceof EntityPlayer)) return;
EntityPlayer player = (EntityPlayer) entity;
if (hasModule(stack, "magnet") && stack.hasTagCompound() && stack.getTagCompound().getBoolean("MagnetOn")) {
AxisAlignedBB box = player.getEntityBoundingBox().grow(9.0D);
for (EntityItem item : world.getEntitiesWithinAABB(EntityItem.class, box)) {
if (item.ticksExisted {G} 30) item.setPosition(player.posX, player.posY + 0.5, player.posZ);
}
for (EntityXPOrb xp : world.getEntitiesWithinAABB(EntityXPOrb.class, box)) {
xp.setPosition(player.posX, player.posY + 0.5, player.posZ);
}
}
}
@Override
public EnumActionResult onItemUse(EntityPlayer player, World world, BlockPos pos, EnumHand hand, EnumFacing facing, float hitX, float hitY, float hitZ) {
ItemStack stack = player.getHeldItem(hand);
String active = getActiveModule(stack);
if (active.isEmpty()) return EnumActionResult.PASS;
if (!world.isRemote) {
NBTTagCompound nbt = stack.getTagCompound();
if (player.isSneaking()) {
if (active.equals("remote_gui") || active.equals("ender_dump") || active.equals("redstone")) {
nbt.setInteger(active + "_x", pos.getX());
nbt.setInteger(active + "_y", pos.getY());
nbt.setInteger(active + "_z", pos.getZ());
nbt.setInteger(active + "_dim", world.provider.getDimension());
nbt.setInteger(active + "_face", facing.getIndex());
nbt.setString(active + "_name", world.getBlockState(pos).getBlock().getLocalizedName());
player.sendStatusMessage(new TextComponentString(TextFormatting.GREEN + "[Планшет] Привязано: " + nbt.getString(active + "_name")), true);
return EnumActionResult.SUCCESS;
}
} else {
if (active.equals("chrono")) {
IBlockState st = world.getBlockState(pos);
TileEntity te = world.getTileEntity(pos);
for (int i = 0; i {L} 200; i++) {
if (te instanceof ITickable) ((ITickable) te).update();
else if (st.getBlock().getTickRandomly()) st.getBlock().updateTick(world, pos, st, world.rand);
}
world.playSound(null, pos, SoundEvents.ENTITY_EXPERIENCE_ORB_PICKUP, SoundCategory.BLOCKS, 0.4F, 1.8F);
player.sendStatusMessage(new TextComponentString(TextFormatting.GOLD + "Ускорение времени x10!"), true);
return EnumActionResult.SUCCESS;
}
if (active.equals("builder")) {
IBlockState targetState = world.getBlockState(pos);
Block targetBlock = targetState.getBlock();
int placed = 0;
for (int dx = -1; dx {L}= 1; dx++) {
for (int dz = -1; dz {L}= 1; dz++) {
BlockPos base = pos.add(facing.getAxis() == EnumFacing.Axis.X ? 0 : dx, facing.getAxis() == EnumFacing.Axis.Y ? 0 : dz, facing.getAxis() == EnumFacing.Axis.Z ? 0 : dx);
BlockPos placePos = base.offset(facing);
if (world.getBlockState(base).getBlock() == targetBlock && world.isAirBlock(placePos)) {
if (consumeBlockFromInv(player, targetBlock, targetBlock.getMetaFromState(targetState))) {
world.setBlockState(placePos, targetState);
placed++;
}
}
}
}
if (placed {G} 0) world.playSound(null, pos, SoundEvents.BLOCK_STONE_PLACE, SoundCategory.BLOCKS, 1.0F, 1.0F);
return EnumActionResult.SUCCESS;
}
if (active.equals("trowel")) {
List{L}Integer{G} blockSlots = new ArrayList{L}Integer{G}();
for (int i = 0; i {L} 9; i++) {
if (!player.inventory.getStackInSlot(i).isEmpty() && player.inventory.getStackInSlot(i).getItem() instanceof ItemBlock) blockSlots.add(i);
}
if (!blockSlots.isEmpty()) {
ItemStack bStack = player.inventory.getStackInSlot(blockSlots.get(world.rand.nextInt(blockSlots.size())));
Block b = ((ItemBlock) bStack.getItem()).getBlock();
BlockPos placePos = pos.offset(facing);
if (world.isAirBlock(placePos)) {
world.setBlockState(placePos, b.getStateFromMeta(bStack.getMetadata()));
if (!player.capabilities.isCreativeMode) bStack.shrink(1);
world.playSound(null, placePos, SoundEvents.BLOCK_STONE_PLACE, SoundCategory.BLOCKS, 1.0F, 1.1F);
}
}
return EnumActionResult.SUCCESS;
}
}
}
return EnumActionResult.PASS;
}
private boolean consumeBlockFromInv(EntityPlayer player, Block block, int meta) {
if (player.capabilities.isCreativeMode) return true;
for (int i = 0; i {L} player.inventory.getSizeInventory(); i++) {
ItemStack s = player.inventory.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() instanceof ItemBlock && ((ItemBlock) s.getItem()).getBlock() == block && s.getMetadata() == meta) {
s.shrink(1);
return true;
}
}
return false;
}
@Override
public ActionResult{L}ItemStack{G} onItemRightClick(World world, EntityPlayer player, EnumHand hand) {
ItemStack stack = player.getHeldItem(hand);
List{L}String{G} mods = getModules(stack);
if (mods.isEmpty()) {
if (!world.isRemote) player.sendStatusMessage(new TextComponentString(TextFormatting.RED + "Планшет пуст! Объедините его с модулем на верстаке."), true);
return new ActionResult{L}ItemStack{G}(EnumActionResult.FAIL, stack);
}
NBTTagCompound nbt = stack.getTagCompound();
if (player.isSneaking()) {
if (!world.isRemote) {
int next = (nbt.getInteger("ActiveIdx") + 1) % mods.size();
nbt.setInteger("ActiveIdx", next);
player.sendStatusMessage(new TextComponentString(TextFormatting.AQUA + "[Режим: " + getTitle(mods.get(next)) + "]"), true);
}
return new ActionResult{L}ItemStack{G}(EnumActionResult.SUCCESS, stack);
}
String active = getActiveModule(stack);
if (!world.isRemote) {
if (active.equals("craft")) {
player.openGui(OmniTechMod.instance, GuiHandler.GUI_CRAFT, world, 0, 0, 0);
} else if (active.equals("magnet")) {
boolean on = !nbt.getBoolean("MagnetOn");
nbt.setBoolean("MagnetOn", on);
player.sendStatusMessage(new TextComponentString(on ? TextFormatting.GREEN + "Магнит: ВКЛ" : TextFormatting.RED + "Магнит: ВЫКЛ"), true);
} else if (active.equals("xp_store")) {
int stored = nbt.getInteger("StoredXP");
if (player.experienceLevel {G} 0) {
nbt.setInteger("StoredXP", stored + player.experienceLevel);
player.addExperienceLevel(-player.experienceLevel);
player.sendStatusMessage(new TextComponentString(TextFormatting.GREEN + "Опыт сохранён! Уровней в планшете: " + nbt.getInteger("StoredXP")), true);
} else if (stored {G} 0) {
player.addExperienceLevel(stored);
nbt.setInteger("StoredXP", 0);
player.sendStatusMessage(new TextComponentString(TextFormatting.AQUA + "Получено уровней опыта: " + stored), true);
}
} else if (active.equals("remote_gui") || active.equals("redstone") || active.equals("ender_dump")) {
if (!nbt.hasKey(active + "_x")) {
player.sendStatusMessage(new TextComponentString(TextFormatting.RED + "Сначала привяжи блок через Shift + ПКМ по нему!"), true);
return new ActionResult{L}ItemStack{G}(EnumActionResult.FAIL, stack);
}
World tw = DimensionManager.getWorld(nbt.getInteger(active + "_dim"));
BlockPos pos = new BlockPos(nbt.getInteger(active + "_x"), nbt.getInteger(active + "_y"), nbt.getInteger(active + "_z"));
if (tw == null || !tw.isBlockLoaded(pos)) {
player.sendStatusMessage(new TextComponentString(TextFormatting.RED + "Чанк с целью выгружен! Поставь Эндер-Якорь."), true);
return new ActionResult{L}ItemStack{G}(EnumActionResult.FAIL, stack);
}
if (active.equals("remote_gui")) {
IBlockState st = tw.getBlockState(pos);
st.getBlock().onBlockActivated(tw, pos, st, player, hand, EnumFacing.byIndex(nbt.getInteger(active + "_face")), 0.5F, 0.5F, 0.5F);
} else if (active.equals("redstone")) {
IBlockState st = tw.getBlockState(pos);
st.getBlock().onBlockActivated(tw, pos, st, player, hand, EnumFacing.UP, 0.5F, 0.5F, 0.5F);
player.sendStatusMessage(new TextComponentString(TextFormatting.GREEN + "Сигнал отправлен!"), true);
} else if (active.equals("ender_dump")) {
TileEntity te = tw.getTileEntity(pos);
if (te != null && te.hasCapability(CapabilityItemHandler.ITEM_HANDLER_CAPABILITY, null)) {
IItemHandler inv = te.getCapability(CapabilityItemHandler.ITEM_HANDLER_CAPABILITY, null);
int moved = 0;
for (int i = 9; i {L} 36; i++) {
ItemStack s = player.inventory.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() != OmniTechMod.TABLET) {
ItemStack rem = ItemHandlerHelper.insertItemStacked(inv, s.copy(), false);
if (rem.getCount() != s.getCount()) moved++;
player.inventory.setInventorySlotContents(i, rem);
}
}
player.sendStatusMessage(new TextComponentString(TextFormatting.LIGHT_PURPLE + "Отправлено стаков на базу: " + moved), true);
}
}
}
}
return new ActionResult{L}ItemStack{G}(EnumActionResult.SUCCESS, stack);
}
@Override public boolean hasEffect(ItemStack stack) { return !getModules(stack).isEmpty(); }
@Override
public void addInformation(ItemStack stack, @Nullable World world, List{L}String{G} tooltip, ITooltipFlag flag) {
List{L}String{G} mods = getModules(stack);
if (mods.isEmpty()) {
tooltip.add(TextFormatting.RED + "Пустой корпус.");
tooltip.add(TextFormatting.GRAY + "Объедините с любым модулем на верстаке.");
return;
}
tooltip.add(TextFormatting.GOLD + "Активный режим: " + TextFormatting.WHITE + getTitle(getActiveModule(stack)));
if (GuiScreen.isShiftKeyDown()) {
tooltip.add(TextFormatting.AQUA + "Shift + ПКМ в воздухе: сменить режим");
tooltip.add(TextFormatting.AQUA + "Shift + ПКМ по блоку: привязать цель");
tooltip.add(TextFormatting.YELLOW + "Модули (" + mods.size() + "/9):");
for (String m : mods) tooltip.add(TextFormatting.GRAY + " - " + getTitle(m));
} else tooltip.add(TextFormatting.DARK_GRAY + "{B1}Зажмите Shift для списка модулей{B2}");
}
}
''')
w("src/main/java/com/omnitech/mod/items/ItemGuideBook.java", '''
package com.omnitech.mod.items;
import com.omnitech.mod.OmniTechMod;
import com.omnitech.mod.gui.GuiHandler;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.util.ActionResult;
import net.minecraft.util.EnumActionResult;
import net.minecraft.util.EnumHand;
import net.minecraft.world.World;
public class ItemGuideBook extends ItemBase {
public ItemGuideBook(String name) { super(name, "Нажми ПКМ для открытия инструкции по моду"); setMaxStackSize(1); }
@Override
public ActionResult{L}ItemStack{G} onItemRightClick(World world, EntityPlayer player, EnumHand hand) {
if (world.isRemote) player.openGui(OmniTechMod.instance, GuiHandler.GUI_GUIDE, world, 0, 0, 0);
return new ActionResult{L}ItemStack{G}(EnumActionResult.SUCCESS, player.getHeldItem(hand));
}
}
''')
w("src/main/java/com/omnitech/mod/items/ItemSilenceAmulet.java", '''
package com.omnitech.mod.items;
import net.minecraft.entity.Entity;
import net.minecraft.entity.monster.EntityCreeper;
import net.minecraft.item.ItemStack;
import net.minecraft.world.World;
public class ItemSilenceAmulet extends ItemBase {
public ItemSilenceAmulet(String name) { super(name, "Блокирует взрывы криперов в радиусе 24 блоков"); setMaxStackSize(1); }
@Override
public void onUpdate(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
if (!world.isRemote && entity.ticksExisted % 5 == 0) {
for (EntityCreeper c : world.getEntitiesWithinAABB(EntityCreeper.class, entity.getEntityBoundingBox().grow(24.0D))) {
if (c.getCreeperState() {G} 0) c.setCreeperState(-1);
}
}
}
}
''')
w("src/main/java/com/omnitech/mod/items/ItemBaubleBox.java", '''
package com.omnitech.mod.items;
import com.omnitech.mod.OmniTechMod;
import com.omnitech.mod.gui.GuiHandler;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.util.ActionResult;
import net.minecraft.util.EnumActionResult;
import net.minecraft.util.EnumHand;
import net.minecraft.world.World;
import net.minecraftforge.items.ItemStackHandler;
public class ItemBaubleBox extends ItemBase {
public ItemBaubleBox(String name) { super(name, "Даёт +18 активных слотов под артефакты (ПКМ открыть)"); setMaxStackSize(1); }
public static ItemStackHandler getInventory(ItemStack stack) {
ItemStackHandler handler = new ItemStackHandler(18);
if (stack.hasTagCompound() && stack.getTagCompound().hasKey("BoxInv")) {
handler.deserializeNBT(stack.getTagCompound().getCompoundTag("BoxInv"));
}
return handler;
}
public static void saveInventory(ItemStack stack, ItemStackHandler handler) {
NBTTagCompound nbt = stack.hasTagCompound() ? stack.getTagCompound() : new NBTTagCompound();
nbt.setTag("BoxInv", handler.serializeNBT());
stack.setTagCompound(nbt);
}
@Override
public ActionResult{L}ItemStack{G} onItemRightClick(World world, EntityPlayer player, EnumHand hand) {
if (!world.isRemote) player.openGui(OmniTechMod.instance, GuiHandler.GUI_BAUBLE_BOX, world, 0, 0, 0);
return new ActionResult{L}ItemStack{G}(EnumActionResult.SUCCESS, player.getHeldItem(hand));
}
@Override
public void onUpdate(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
ItemStackHandler inv = getInventory(stack);
for (int i = 0; i {L} inv.getSlots(); i++) {
ItemStack sub = inv.getStackInSlot(i);
if (!sub.isEmpty()) sub.getItem().onUpdate(sub, world, entity, i, false);
}
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockBase.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.block.Block;
import net.minecraft.block.material.Material;
import net.minecraft.util.ResourceLocation;
public class BlockBase extends Block {
public BlockBase(String name, Material mat, float hardness) {
super(mat);
setHardness(hardness);
setRegistryName(new ResourceLocation(OmniTechMod.MODID, name));
setUnlocalizedName(OmniTechMod.MODID + "." + name);
setCreativeTab(OmniTechMod.TAB);
OmniTechMod.BLOCKS.add(this);
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockEnderAnchor.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.tiles.TileEnderAnchor;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.IBlockState;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.world.World;
import javax.annotation.Nullable;
public class BlockEnderAnchor extends BlockBase {
public BlockEnderAnchor(String name) { super(name, Material.IRON, 5.0F); setLightLevel(0.5F); }
@Override public boolean hasTileEntity(IBlockState state) { return true; }
@Nullable @Override public TileEntity createTileEntity(World world, IBlockState state) { return new TileEnderAnchor(); }
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockWitherCage.java", '''
package com.omnitech.mod.blocks;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Explosion;
import net.minecraft.world.IBlockAccess;
import net.minecraft.world.World;
public class BlockWitherCage extends BlockBase {
public BlockWitherCage(String name) { super(name, Material.ROCK, 25.0F); setResistance(6000000.0F); }
@Override public boolean canEntityDestroy(IBlockState state, IBlockAccess world, BlockPos pos, Entity entity) { return false; }
@Override public void onBlockExploded(World world, BlockPos pos, Explosion explosion) {}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockWitherOre.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.IBlockState;
import net.minecraft.item.Item;
import java.util.Random;
public class BlockWitherOre extends BlockBase {
public BlockWitherOre(String name) { super(name, Material.ROCK, 4.0F); setHarvestLevel("pickaxe", 2); }
@Override public Item getItemDropped(IBlockState state, Random rand, int fortune) { return OmniTechMod.WITHER_ESSENCE; }
@Override public int quantityDropped(Random random) { return 1 + random.nextInt(2); }
@Override public int quantityDroppedWithBonus(int fortune, Random random) { return quantityDropped(random) + (fortune {G} 0 ? random.nextInt(fortune + 1) : 0); }
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockPhytoIncubator.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
import com.omnitech.mod.gui.GuiHandler;
import com.omnitech.mod.tiles.TilePhytoIncubator;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.EnumHand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import javax.annotation.Nullable;
public class BlockPhytoIncubator extends BlockBase {
public BlockPhytoIncubator(String name) { super(name, Material.IRON, 5.0F); }
@Override public boolean hasTileEntity(IBlockState state) { return true; }
@Nullable @Override public TileEntity createTileEntity(World world, IBlockState state) { return new TilePhytoIncubator(); }
@Override public boolean onBlockActivated(World world, BlockPos pos, IBlockState state, EntityPlayer player, EnumHand hand, EnumFacing facing, float hitX, float hitY, float hitZ) {
if (!world.isRemote) player.openGui(OmniTechMod.instance, GuiHandler.GUI_PHYTO, world, pos.getX(), pos.getY(), pos.getZ());
return true;
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockCulinaryVendor.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
import com.omnitech.mod.gui.GuiHandler;
import com.omnitech.mod.tiles.TileCulinaryVendor;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.EnumHand;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import javax.annotation.Nullable;
public class BlockCulinaryVendor extends BlockBase {
public BlockCulinaryVendor(String name) { super(name, Material.IRON, 5.0F); }
@Override public boolean hasTileEntity(IBlockState state) { return true; }
@Nullable @Override public TileEntity createTileEntity(World world, IBlockState state) { return new TileCulinaryVendor(); }
@Override public boolean onBlockActivated(World world, BlockPos pos, IBlockState state, EntityPlayer player, EnumHand hand, EnumFacing facing, float hitX, float hitY, float hitZ) {
if (!world.isRemote) player.openGui(OmniTechMod.instance, GuiHandler.GUI_VENDOR, world, pos.getX(), pos.getY(), pos.getZ());
return true;
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockScarecrow.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.tiles.TileScarecrow;
import net.minecraft.block.material.Material;
import net.minecraft.block.state.IBlockState;
import net.minecraft.entity.Entity;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Explosion;
import net.minecraft.world.IBlockAccess;
import net.minecraft.world.World;
import javax.annotation.Nullable;
public class BlockScarecrow extends BlockBase {
public BlockScarecrow(String name) { super(name, Material.WOOD, 2.0F); setResistance(6000000.0F); }
@Override public boolean hasTileEntity(IBlockState state) { return true; }
@Nullable @Override public TileEntity createTileEntity(World world, IBlockState state) { return new TileScarecrow(); }
@Override public boolean canEntityDestroy(IBlockState state, IBlockAccess world, BlockPos pos, Entity entity) { return false; }
@Override public void onBlockExploded(World world, BlockPos pos, Explosion explosion) {}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TileEnderAnchor.java", '''
package com.omnitech.mod.tiles;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ITickable;
import net.minecraft.util.math.ChunkPos;
import net.minecraftforge.common.ForgeChunkManager;
public class TileEnderAnchor extends TileEntity implements ITickable {
private ForgeChunkManager.Ticket ticket;
@Override
public void update() {
if (!world.isRemote && ticket == null) {
ticket = ForgeChunkManager.requestTicket(OmniTechMod.MODID, world, ForgeChunkManager.Type.NORMAL);
if (ticket != null) {
ChunkPos c = new ChunkPos(pos);
for (int dx = -1; dx {L}= 1; dx++)
for (int dz = -1; dz {L}= 1; dz++)
ForgeChunkManager.forceChunk(ticket, new ChunkPos(c.x + dx, c.z + dz));
}
}
}
@Override
public void invalidate() {
super.invalidate();
if (ticket != null) { ForgeChunkManager.releaseTicket(ticket); ticket = null; }
}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TileScarecrow.java", '''
package com.omnitech.mod.tiles;
import net.minecraft.entity.monster.EntityMob;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ITickable;
import net.minecraft.util.math.AxisAlignedBB;
public class TileScarecrow extends TileEntity implements ITickable {
@Override
public void update() {
if (!world.isRemote && world.getTotalWorldTime() % 10 == 0) {
AxisAlignedBB box = new AxisAlignedBB(pos).grow(24.0D);
for (EntityMob mob : world.getEntitiesWithinAABB(EntityMob.class, box)) {
mob.setAttackTarget(null);
mob.getNavigator().tryMoveToXYZ(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 1.15D);
}
}
}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TilePhytoIncubator.java", '''
package com.omnitech.mod.tiles;
import net.minecraft.block.BlockBush;
import net.minecraft.block.BlockSapling;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.ITickable;
import net.minecraftforge.common.IPlantable;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.items.CapabilityItemHandler;
import net.minecraftforge.items.ItemStackHandler;
import javax.annotation.Nullable;
public class TilePhytoIncubator extends TileEntity implements ITickable {
public final ItemStackHandler inv = new ItemStackHandler(18) {
@Override public int getSlotLimit(int slot) { return slot {L} 9 ? 16 : 64; }
@Override public boolean isItemValid(int slot, ItemStack stack) {
if (slot {G} 8) return false;
return stack.getItem() instanceof IPlantable || (stack.getItem() instanceof ItemBlock && ((ItemBlock) stack.getItem()).getBlock() instanceof BlockBush);
}
};
private int timer = 0;
@Override
public void update() {
if (world.isRemote) return;
timer++;
if (timer {G} 99) {
timer = 0;
for (int i = 0; i {L} 9; i++) {
ItemStack seed = inv.getStackInSlot(i);
if (!seed.isEmpty()) {
ItemStack harvest = getHarvestFor(seed);
int mult = Math.max(1, seed.getCount() / 4);
harvest.setCount(harvest.getCount() * mult);
insertOutput(harvest);
}
}
markDirty();
}
}
private void insertOutput(ItemStack out) {
ItemStack rem = out;
for (int i = 9; i {L} 18 && !rem.isEmpty(); i++) rem = inv.insertItem(i, rem, false);
}
private ItemStack getHarvestFor(ItemStack seed) {
if (seed.getItem() == Items.WHEAT_SEEDS) return new ItemStack(Items.WHEAT);
if (seed.getItem() == Items.CARROT) return new ItemStack(Items.CARROT);
if (seed.getItem() == Items.POTATO) return new ItemStack(Items.POTATO);
if (seed.getItem() == Items.BEETROOT_SEEDS) return new ItemStack(Items.BEETROOT);
if (seed.getItem() == Items.MELON_SEEDS) return new ItemStack(Items.MELON);
if (seed.getItem() == Items.PUMPKIN_SEEDS) return new ItemStack(Blocks.PUMPKIN);
if (seed.getItem() == Items.NETHER_WART) return new ItemStack(Items.NETHER_WART);
if (seed.getItem() instanceof ItemBlock && ((ItemBlock) seed.getItem()).getBlock() instanceof BlockSapling) {
return new ItemStack(Blocks.LOG, 2, seed.getMetadata() & 3);
}
return seed.copy();
}
@Override public NBTTagCompound writeToNBT(NBTTagCompound c) { super.writeToNBT(c); c.setTag("Inv", inv.serializeNBT()); return c; }
@Override public void readFromNBT(NBTTagCompound c) { super.readFromNBT(c); if (c.hasKey("Inv")) inv.deserializeNBT(c.getCompoundTag("Inv")); }
@Override public boolean hasCapability(Capability{L}?{G} cap, @Nullable EnumFacing f) { return cap == CapabilityItemHandler.ITEM_HANDLER_CAPABILITY || super.hasCapability(cap, f); }
@Nullable @Override public {L}T{G} T getCapability(Capability{L}T{G} cap, @Nullable EnumFacing f) {
if (cap == CapabilityItemHandler.ITEM_HANDLER_CAPABILITY) return CapabilityItemHandler.ITEM_HANDLER_CAPABILITY.cast(inv);
return super.getCapability(cap, f);
}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TileCulinaryVendor.java", '''
package com.omnitech.mod.tiles;
import net.minecraft.init.Items;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.ITickable;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.items.CapabilityItemHandler;
import net.minecraftforge.items.ItemStackHandler;
import javax.annotation.Nullable;
public class TileCulinaryVendor extends TileEntity implements ITickable {
public final ItemStackHandler inv = new ItemStackHandler(3);
@Override
public void update() {
if (world.isRemote || world.getTotalWorldTime() % 10 != 0) return;
ItemStack pay = inv.getStackInSlot(0);
ItemStack filter = inv.getStackInSlot(1);
if (pay.isEmpty()) return;
Item targetFood = filter.isEmpty() ? Items.COOKED_BEEF : filter.getItem();
int cost = 0;
ItemStack reward = ItemStack.EMPTY;
if (pay.getItem() == Items.COAL && pay.getCount() {G} 3) {
cost = 4; reward = new ItemStack(filter.isEmpty() ? Items.BREAD : targetFood, 2);
} else if (pay.getItem() == Items.IRON_INGOT && pay.getCount() {G} 1) {
cost = 2; reward = new ItemStack(targetFood, 3);
} else if (pay.getItem() == Items.GOLD_INGOT && pay.getCount() {G} 1) {
cost = 2; reward = new ItemStack(filter.isEmpty() ? Items.GOLDEN_CARROT : targetFood, 3);
} else if (pay.getItem() == Items.EMERALD && pay.getCount() {G} 1) {
cost = 2; reward = new ItemStack(targetFood, 8);
} else if (pay.getItem() == Items.DIAMOND && pay.getCount() {G} 0) {
cost = 1; reward = new ItemStack(filter.isEmpty() ? Items.GOLDEN_APPLE : targetFood, 1);
}
if (cost {G} 0 && !reward.isEmpty()) {
ItemStack rem = inv.insertItem(2, reward, true);
if (rem.isEmpty()) {
inv.extractItem(0, cost, false);
inv.insertItem(2, reward, false);
markDirty();
}
}
}
@Override public NBTTagCompound writeToNBT(NBTTagCompound c) { super.writeToNBT(c); c.setTag("Inv", inv.serializeNBT()); return c; }
@Override public void readFromNBT(NBTTagCompound c) { super.readFromNBT(c); if (c.hasKey("Inv")) inv.deserializeNBT(c.getCompoundTag("Inv")); }
@Override public boolean hasCapability(Capability{L}?{G} cap, @Nullable EnumFacing f) { return cap == CapabilityItemHandler.ITEM_HANDLER_CAPABILITY || super.hasCapability(cap, f); }
@Nullable @Override public {L}T{G} T getCapability(Capability{L}T{G} cap, @Nullable EnumFacing f) {
if (cap == CapabilityItemHandler.ITEM_HANDLER_CAPABILITY) return CapabilityItemHandler.ITEM_HANDLER_CAPABILITY.cast(inv);
return super.getCapability(cap, f);
}
}
''')
w("src/main/java/com/omnitech/mod/enchant/EnchantmentSealOfDecay.java", '''
package com.omnitech.mod.enchant;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.enchantment.Enchantment;
import net.minecraft.enchantment.EnumEnchantmentType;
import net.minecraft.inventory.EntityEquipmentSlot;
import net.minecraft.util.ResourceLocation;
public class EnchantmentSealOfDecay extends Enchantment {
public EnchantmentSealOfDecay() {
super(Rarity.RARE, EnumEnchantmentType.WEAPON, new EntityEquipmentSlot{B1}{B2}{EntityEquipmentSlot.MAINHAND});
setRegistryName(new ResourceLocation(OmniTechMod.MODID, "seal_of_decay"));
setName(OmniTechMod.MODID + ".seal_of_decay");
}
@Override public int getMaxLevel() { return 3; }
@Override public int getMinEnchantability(int level) { return 15 + (level - 1) * 9; }
}
''')
w("src/main/java/com/omnitech/mod/world/WorldGenWitherOre.java", '''
package com.omnitech.mod.world;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.block.state.pattern.BlockMatcher;
import net.minecraft.init.Blocks;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraft.world.chunk.IChunkProvider;
import net.minecraft.world.gen.IChunkGenerator;
import net.minecraft.world.gen.feature.WorldGenMinable;
import net.minecraftforge.fml.common.IWorldGenerator;
import java.util.Random;
public class WorldGenWitherOre implements IWorldGenerator {
@Override
public void generate(Random random, int chunkX, int chunkZ, World world, IChunkGenerator chunkGenerator, IChunkProvider chunkProvider) {
if (world.provider.getDimension() == -1) {
runGen(new WorldGenMinable(OmniTechMod.WITHER_ORE.getDefaultState(), 4, BlockMatcher.forBlock(Blocks.NETHERRACK)), world, random, chunkX, chunkZ, 12, 10, 115);
} else if (world.provider.getDimension() == 0) {
runGen(new WorldGenMinable(OmniTechMod.WITHER_ORE.getDefaultState(), 3), world, random, chunkX, chunkZ, 4, 5, 22);
}
}
private void runGen(WorldGenMinable gen, World world, Random rand, int cx, int cz, int chances, int minY, int maxY) {
for (int i = 0; i {L} chances; i++) {
BlockPos pos = new BlockPos(cx * 16 + rand.nextInt(16), minY + rand.nextInt(maxY - minY), cz * 16 + rand.nextInt(16));
gen.generate(world, rand, pos);
}
}
}
''')
w("src/main/java/com/omnitech/mod/OmniEventHandler.java", '''
package com.omnitech.mod;
import net.minecraft.enchantment.EnchantmentHelper;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.item.EntityItem;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.util.text.TextFormatting;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.common.gameevent.PlayerEvent;
import net.minecraftforge.items.ItemHandlerHelper;
public class OmniEventHandler {
@SubscribeEvent
public void onPlayerLogin(PlayerEvent.PlayerLoggedInEvent event) {
EntityPlayer player = event.player;
NBTTagCompound data = player.getEntityData();
NBTTagCompound persistent = data.getCompoundTag(EntityPlayer.PERSISTED_NBT_TAG);
if (!persistent.getBoolean("omnitech_guide_given")) {
persistent.setBoolean("omnitech_guide_given", true);
data.setTag(EntityPlayer.PERSISTED_NBT_TAG, persistent);
ItemHandlerHelper.giveItemToPlayer(player, new ItemStack(OmniTechMod.GUIDE));
}
}
@SubscribeEvent
public void onLivingDrops(LivingDropsEvent event) {
if (event.getSource().getTrueSource() instanceof EntityPlayer) {
EntityPlayer player = (EntityPlayer) event.getSource().getTrueSource();
ItemStack weapon = player.getHeldItemMainhand();
int lvl = EnchantmentHelper.getEnchantmentLevel(OmniTechMod.SEAL_OF_DECAY, weapon);
EntityLivingBase target = event.getEntityLiving();
if (lvl {G} 0 && target != null && target.getMaxHealth() {G} 19.9F) {
NBTTagCompound nbt = weapon.hasTagCompound() ? weapon.getTagCompound() : new NBTTagCompound();
int kills = nbt.getInteger("DecayKills") + 1;
int threshold = lvl == 1 ? 10 : (lvl == 2 ? 8 : 6);
if (kills {G} threshold - 1) {
kills = 0;
event.getDrops().add(new EntityItem(target.world, target.posX, target.posY, target.posZ, new ItemStack(OmniTechMod.WITHER_ESSENCE)));
player.sendStatusMessage(new TextComponentString(TextFormatting.DARK_PURPLE + "{B1}Печать Разложения{B2} Эссенция Иссушения извлечена!"), true);
}
nbt.setInteger("DecayKills", kills);
weapon.setTagCompound(nbt);
}
}
}
}
''')
w("src/main/java/com/omnitech/mod/gui/GuiHandler.java", '''
package com.omnitech.mod.gui;
import com.omnitech.mod.items.ItemBaubleBox;
import com.omnitech.mod.tiles.TileCulinaryVendor;
import com.omnitech.mod.tiles.TilePhytoIncubator;
import net.minecraft.client.gui.GuiScreen;
import net.minecraft.client.gui.inventory.GuiContainer;
import net.minecraft.client.gui.inventory.GuiCrafting;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.inventory.*;
import net.minecraft.item.ItemStack;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraftforge.fml.common.network.IGuiHandler;
import net.minecraftforge.items.ItemStackHandler;
import net.minecraftforge.items.SlotItemHandler;
import javax.annotation.Nullable;
import java.io.IOException;
public class GuiHandler implements IGuiHandler {
public static final int GUI_CRAFT = 1;
public static final int GUI_GUIDE = 2;
public static final int GUI_BAUBLE_BOX = 3;
public static final int GUI_PHYTO = 4;
public static final int GUI_VENDOR = 5;
@Nullable
@Override
public Object getServerGuiElement(int ID, EntityPlayer player, World world, int x, int y, int z) {
if (ID == GUI_CRAFT) {
return new ContainerWorkbench(player.inventory, world, player.getPosition()) {
@Override public boolean canInteractWith(EntityPlayer playerIn) { return true; }
};
}
if (ID == GUI_BAUBLE_BOX) {
ItemStack box = player.getHeldItemMainhand();
ItemStackHandler handler = ItemBaubleBox.getInventory(box);
return new Container() {
{
for (int r = 0; r {L} 2; r++)
for (int c = 0; c {L} 9; c++)
addSlotToContainer(new SlotItemHandler(handler, c + r * 9, 8 + c * 18, 18 + r * 18));
for (int r = 0; r {L} 3; r++)
for (int c = 0; c {L} 9; c++)
addSlotToContainer(new Slot(player.inventory, c + r * 9 + 9, 8 + c * 18, 68 + r * 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(player.inventory, c, 8 + c * 18, 126));
}
@Override public boolean canInteractWith(EntityPlayer p) { return true; }
@Override public void onContainerClosed(EntityPlayer p) {
super.onContainerClosed(p);
ItemBaubleBox.saveInventory(box, handler);
}
};
}
TileEntity te = world.getTileEntity(new BlockPos(x, y, z));
if (ID == GUI_PHYTO && te instanceof TilePhytoIncubator) {
TilePhytoIncubator phyto = (TilePhytoIncubator) te;
return new Container() {
{
for (int c = 0; c {L} 9; c++) addSlotToContainer(new SlotItemHandler(phyto.inv, c, 8 + c * 18, 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new SlotItemHandler(phyto.inv, c + 9, 8 + c * 18, 50));
for (int r = 0; r {L} 3; r++)
for (int c = 0; c {L} 9; c++)
addSlotToContainer(new Slot(player.inventory, c + r * 9 + 9, 8 + c * 18, 84 + r * 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(player.inventory, c, 8 + c * 18, 142));
}
@Override public boolean canInteractWith(EntityPlayer p) { return true; }
};
}
if (ID == GUI_VENDOR && te instanceof TileCulinaryVendor) {
TileCulinaryVendor vendor = (TileCulinaryVendor) te;
return new Container() {
{
addSlotToContainer(new SlotItemHandler(vendor.inv, 0, 44, 35));
addSlotToContainer(new SlotItemHandler(vendor.inv, 1, 80, 35));
addSlotToContainer(new SlotItemHandler(vendor.inv, 2, 116, 35));
for (int r = 0; r {L} 3; r++)
for (int c = 0; c {L} 9; c++)
addSlotToContainer(new Slot(player.inventory, c + r * 9 + 9, 8 + c * 18, 84 + r * 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(player.inventory, c, 8 + c * 18, 142));
}
@Override public boolean canInteractWith(EntityPlayer p) { return true; }
};
}
return null;
}
@Nullable
@Override
public Object getClientGuiElement(int ID, EntityPlayer player, World world, int x, int y, int z) {
if (ID == GUI_CRAFT) return new GuiCrafting(player.inventory, world);
if (ID == GUI_GUIDE) return new GuiGuide();
Container c = (Container) getServerGuiElement(ID, player, world, x, y, z);
if (c != null) return new GuiSimpleBox(c, ID);
return null;
}
public static class GuiSimpleBox extends GuiContainer {
private final int type;
public GuiSimpleBox(Container inv, int type) { super(inv); this.type = type; this.ySize = 166; }
@Override
protected void drawGuiContainerBackgroundLayer(float partialTicks, int mouseX, int mouseY) {
drawDefaultBackground();
drawRect(guiLeft, guiTop, guiLeft + xSize, guiTop + ySize, 0xCC222222);
for (Slot s : inventorySlots.inventorySlots) {
drawRect(guiLeft + s.xPos - 1, guiTop + s.yPos - 1, guiLeft + s.xPos + 17, guiTop + s.yPos + 17, 0xFF555555);
}
}
@Override
protected void drawGuiContainerForegroundLayer(int mouseX, int mouseY) {
if (type == GUI_BAUBLE_BOX) fontRenderer.drawString("Эндер-Шкатулка (+18 слотов)", 8, 6, 0xFFFFFF);
if (type == GUI_PHYTO) fontRenderer.drawString("Фито-Инкубатор: Верх-Семена(16) | Низ-Урожай", 6, 6, 0x55FF55);
if (type == GUI_VENDOR) {
fontRenderer.drawString("Кулинарный Автомат", 8, 6, 0xFFAA00);
fontRenderer.drawString("Оплата  |  Образец  |  Выдача", 32, 22, 0xCCCCCC);
fontRenderer.drawString("4Угля=2Хлеб | 2Жел=3Еды | 2Зол=3Морк", 8, 60, 0xAAAAAA);
}
}
}
public static class GuiGuide extends GuiScreen {
private int page = 0;
private final String{B1}{B2}{B1}{B2} pages = {
{"1. Модульный Планшет", "Базовый планшет при крафте пуст.", "Объедини его на верстаке с любым из 9 модулей:", "- Око Доступа: Shift+ПКМ по блоку, ПКМ открыть GUI.", "- Посох Строителя: достраивает стену 3x3.", "- Шпатель: ставит случайный блок из хотбара.", "- Хроно-Ускоритель: ускоряет механизм в 10 раз.", "- Умный Магнит, Эндер-Сброс, Сборщик Опыта,", "  Редстоун-Пульт и Карманный Верстак.", "Shift + ПКМ в воздухе меняет режим!"},
{"2. Эндер-Шкатулка и Амулет", "Эндер-Шкатулка открывает +18 активных слотов", "при нажатии ПКМ. Все кольца и амулеты внутри", "продолжают работать из вашего инвентаря!", "Амулет Подавления отключает взрывы криперов", "в радиусе 24 блоков (работает и из шкатулки)."},
{"3. Ферма, Еда и Чанки", "Эндер-Якорь держит чанки 3x3 активными всегда.", "Фито-Инкубатор (крафт со Звездой Незера):", "9 слотов под семена или саженцы (макс. 16).", "Выращивает дерево и урожай x2 быстрее.", "Кулинарный Автомат меняет уголь, железо,", "золото, изумруды и алмазы на выбранную еду."},
{"4. Добыча Черепов Иссушителя", "Руда Иссушения спавнится в Аду и глубоко в мире.", "Зачарование 'Печать Разложения' на меч:", "каждый 10-й убитый моб с 20+ HP роняет эссенцию.", "9 Эссенций Иссушения = 1 Череп Визер-Скелета.", "Используйте Бессмертное Пугало и Блок Сдерживания,", "чтобы безопасно закрыть и убить Иссушителя!"}
};
@Override
public void drawScreen(int mouseX, int mouseY, float partialTicks) {
drawDefaultBackground();
int w = 270, h = 165;
int x = (width - w) / 2, y = (height - h) / 2;
drawRect(x, y, x + w, y + h, 0xEE181820);
fontRenderer.drawString(pages{B1}page{B2}{B1}0{B2}, x + 10, y + 10, 0xFFAA00);
for (int i = 1; i {L} pages{B1}page{B2}.length; i++) fontRenderer.drawString(pages{B1}page{B2}{B1}i{B2}, x + 10, y + 15 + i * 12, 0xEEEEEE);
fontRenderer.drawString("Кликните мышью для следующей страницы (" + (page + 1) + "/4)", x + 10, y + h - 15, 0x888888);
super.drawScreen(mouseX, mouseY, partialTicks);
}
@Override
protected void mouseClicked(int mouseX, int mouseY, int mouseButton) throws IOException {
page = (page + 1) % pages.length;
super.mouseClicked(mouseX, mouseY, mouseButton);
}
@Override public boolean doesGuiPauseGame() { return false; }
}
}
''')
lang_data = '''itemGroup.omnitech=OmniTech & Wither Tools
item.omnitech.engineer_tablet.name=Модульный Планшет Инженера
item.omnitech.guide_book.name=Книга Инженера (Гайд)
item.omnitech.wither_essence.name=Эссенция Иссушения
item.omnitech.silence_amulet.name=Амулет Подавления
item.omnitech.bauble_box.name=Эндер-Шкатулка (+18 слотов)
item.omnitech.mod_remote_gui.name=Модуль: Око Доступа
item.omnitech.mod_builder.name=Модуль: Посох Строителя
item.omnitech.mod_trowel.name=Модуль: Шпатель
item.omnitech.mod_chrono.name=Модуль: Хроно-Ускоритель
item.omnitech.mod_magnet.name=Модуль: Умный Магнит
item.omnitech.mod_ender_dump.name=Модуль: Эндер-Сброс
item.omnitech.mod_xp.name=Модуль: Сборщик Опыта
item.omnitech.mod_redstone.name=Модуль: Редстоун-Пульт
item.omnitech.mod_craft.name=Модуль: Карманный Верстак
tile.omnitech.ender_anchor.name=Эндер-Якорь (Прогрузчик чанков)
tile.omnitech.phyto_incubator.name=Фито-Инкубатор
tile.omnitech.culinary_vendor.name=Кулинарный Автомат
tile.omnitech.wither_ore.name=Руда Иссушения
tile.omnitech.wither_cage.name=Блок Сдерживания Иссушителя
tile.omnitech.grim_scarecrow.name=Мрачное Пугало
enchantment.omnitech.seal_of_decay=Печать Разложения
'''
w("src/main/resources/assets/omnitech/lang/ru_ru.lang", lang_data)
w("src/main/resources/assets/omnitech/lang/en_us.lang", lang_data)
w("src/main/resources/mcmod.info", '[{"modid":"omnitech","name":"OmniTech & Wither Tools","description":"Модульный планшет, фермы, шкатулка артефактов, магазин еды и добыча Иссушителей.","version":"1.0","mcversion":"1.12.2","authorList":["AI"]}]')
items = {
"engineer_tablet": (60, 180, 220), "guide_book": (180, 120, 50), "wither_essence": (70, 50, 90),
"silence_amulet": (100, 200, 150), "bauble_box": (140, 60, 200),
"mod_remote_gui": (50, 200, 180), "mod_builder": (80, 160, 240), "mod_trowel": (180, 180, 180),
"mod_chrono": (240, 200, 50), "mod_magnet": (220, 60, 60), "mod_ender_dump": (120, 40, 180),
"mod_xp": (100, 240, 80), "mod_redstone": (200, 30, 30), "mod_craft": (160, 110, 60)
}
blocks = {
"ender_anchor": (40, 20, 70), "phyto_incubator": (60, 160, 70), "culinary_vendor": (200, 140, 40),
"wither_ore": (50, 40, 55), "wither_cage": (30, 30, 35), "grim_scarecrow": (190, 130, 30)
}
list(map(lambda kv: (png(f"src/main/resources/assets/omnitech/textures/items/{kv[0]}.png", *kv[1]), w(f"src/main/resources/assets/omnitech/models/item/{kv[0]}.json", f'{{"parent":"item/generated","textures":{{"layer0":"omnitech:items/{kv[0]}"}}}}')), items.items()))
list(map(lambda kv: (png(f"src/main/resources/assets/omnitech/textures/blocks/{kv[0]}.png", *kv[1]), w(f"src/main/resources/assets/omnitech/models/block/{kv[0]}.json", f'{{"parent":"block/cube_all","textures":{{"all":"omnitech:blocks/{kv[0]}"}}}}'), w(f"src/main/resources/assets/omnitech/models/item/{kv[0]}.json", f'{{"parent":"omnitech:block/{kv[0]}"}}'), w(f"src/main/resources/assets/omnitech/blockstates/{kv[0]}.json", f'{{"variants":{{"normal":{{"model":"omnitech:{kv[0]}"}}}}}}')), blocks.items()))
print("OK!")
open("src/main/java/com/omnitech/mod/items/ItemEngineerTablet.java", "w", encoding="utf-8").write(open("src/main/java/com/omnitech/mod/items/ItemEngineerTablet.java", encoding="utf-8").read().replace("byIndex", "getFront"))
