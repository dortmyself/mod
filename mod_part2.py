from mod_part1 import w

w("src/main/java/com/omnitech/mod/OmniTechMod.java", '''
package com.omnitech.mod;

import com.omnitech.mod.blocks.*;
import com.omnitech.mod.enchant.EnchantmentSealOfDecay;
import com.omnitech.mod.gui.GuiHandler;
import com.omnitech.mod.items.*;
import com.omnitech.mod.network.NetHandler;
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

    public static final List{L}Item{G} ITEMS = new ArrayList{L}Item{G}();
    public static final List{L}Block{G} BLOCKS = new ArrayList{L}Block{G}();

    public static final CreativeTabs TAB = new CreativeTabs(MODID) {
        @Override public ItemStack getTabIconItem() { return new ItemStack(TABLET); }
    };

    public static final Item TABLET = new ItemEngineerTablet("engineer_tablet");
    public static final Item GUIDE = new ItemGuideBook("guide_book");
    public static final Item WITHER_ESSENCE = new ItemBase("wither_essence", "Сложите 4 штуки (2x2) для создания Блока Эссенции Иссушения");
    public static final Item SILENCE_AMULET = new ItemSilenceAmulet("silence_amulet");
    public static final Item BAUBLE_BOX = new ItemBaubleBox("bauble_box");

    public static final Item MOD_REMOTE_GUI = new ItemModule("mod_remote_gui", "remote_gui", "Око Доступа (Удаленный GUI)");
    public static final Item MOD_BUILDER = new ItemModule("mod_builder", "builder", "Посох Строителя (Плоскость)");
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
    public static final Block WITHER_ORE = new BlockWitherOre("wither_ore", false);
    public static final Block NETHER_WITHER_ORE = new BlockWitherOre("nether_wither_ore", true);
    public static final Block WITHER_ESSENCE_BLOCK = new BlockBase("wither_essence_block", net.minecraft.block.material.Material.ROCK, 3.0F);
    public static final Block IRON_OBSIDIAN = new BlockIronObsidian("iron_obsidian");
    public static final Block SCARECROW = new BlockScarecrow("grim_scarecrow");

    public static final Enchantment SEAL_OF_DECAY = new EnchantmentSealOfDecay();

    @Mod.EventHandler
    public void preInit(FMLPreInitializationEvent event) {
        MinecraftForge.EVENT_BUS.register(this);
        MinecraftForge.EVENT_BUS.register(new OmniEventHandler());
        NetHandler.init();
        if (event.getSide() == Side.CLIENT) ClientControls.init();
        NetworkRegistry.INSTANCE.registerGuiHandler(this, new GuiHandler());

        GameRegistry.registerTileEntity(TileEnderAnchor.class, new ResourceLocation(MODID, "te_anchor"));
        GameRegistry.registerTileEntity(TilePhytoIncubator.class, new ResourceLocation(MODID, "te_phyto"));
        GameRegistry.registerTileEntity(TileCulinaryVendor.class, new ResourceLocation(MODID, "te_vendor"));
        GameRegistry.registerTileEntity(TileScarecrow.class, new ResourceLocation(MODID, "te_scarecrow"));

        GameRegistry.registerWorldGenerator(new WorldGenWitherOre(), 0);
        ForgeChunkManager.setForcedChunkLoadingCallback(this, (tickets, world) -{G} {
            for (ForgeChunkManager.Ticket t : tickets) {
                net.minecraft.util.math.BlockPos pos = net.minecraft.util.math.BlockPos.fromLong(t.getModData().getLong("pos"));
                if (world.getBlockState(pos).getBlock() != ENDER_ANCHOR) ForgeChunkManager.releaseTicket(t);
            }
        });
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

        addShaped(event, "essence_block_rec", new ItemStack(WITHER_ESSENCE_BLOCK), "EE", "EE", 'E', WITHER_ESSENCE);
        event.getRegistry().register(new ShapelessOreRecipe(new ResourceLocation(MODID, "essence_unpack"), new ItemStack(WITHER_ESSENCE, 4), WITHER_ESSENCE_BLOCK).setRegistryName(new ResourceLocation(MODID, "essence_unpack")));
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

        addShaped(event, "silence_rec", new ItemStack(SILENCE_AMULET), "SNS", "EGI", " W ", 'S', Items.STRING, 'N', "nuggetGold", 'E', WITHER_ESSENCE, 'G', Items.GUNPOWDER, 'I', "ingotIron", 'W', Blocks.WOOL);
        addShaped(event, "bbox_rec", new ItemStack(BAUBLE_BOX), "GLG", "ECE", "GLG", 'G', "ingotGold", 'L', Items.LEATHER, 'E', Items.ENDER_PEARL, 'C', Blocks.ENDER_CHEST);
        addShaped(event, "anchor_rec", new ItemStack(ENDER_ANCHOR), "OEO", "GCG", "OAO", 'O', Blocks.OBSIDIAN, 'E', Items.ENDER_EYE, 'G', "ingotGold", 'C', Blocks.ENDER_CHEST, 'A', "blockIron");
	addShaped(event, "phyto_rec", new ItemStack(PHYTO_INCUBATOR), "DND", "SOS", "ECE", 'D', "blockDiamond", 'N', Items.NETHER_STAR, 'S', "dustGlowstone", 'O', Blocks.OBSERVER, 'E', Blocks.OBSIDIAN, 'C', Blocks.ENDER_CHEST);
addShaped(event, "vendor_rec", new ItemStack(CULINARY_VENDOR), "IGI", "DAD", "OCO", 'I', "blockIron", 'G', Blocks.GLASS, 'D', Blocks.DISPENSER, 'A', Items.GOLDEN_APPLE, 'O', Blocks.OBSIDIAN, 'C', Blocks.ENDER_CHEST);
addShaped(event, "iron_obs_rec", new ItemStack(IRON_OBSIDIAN, 8), "IBI", "BDB", "IBI", 'I', "blockIron", 'B', WITHER_ESSENCE_BLOCK, 'D', "blockDiamond");
addShaped(event, "totem_rec", new ItemStack(SCARECROW), " P ", "BEB", " I ", 'P', Blocks.LIT_PUMPKIN, 'B', WITHER_ESSENCE_BLOCK, 'E', Items.ENDER_EYE, 'I', "blockIron");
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
w("src/main/java/com/omnitech/mod/ClientControls.java", '''
package com.omnitech.mod;
import com.omnitech.mod.network.NetHandler;
import net.minecraft.client.Minecraft;
import net.minecraft.client.settings.KeyBinding;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.RayTraceResult;
import net.minecraftforge.client.event.MouseEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.client.registry.ClientRegistry;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.common.gameevent.InputEvent;
import net.minecraftforge.fml.relauncher.Side;
import net.minecraftforge.fml.relauncher.SideOnly;
import org.lwjgl.input.Keyboard;
@SideOnly(Side.CLIENT)
public class ClientControls {
public static KeyBinding KEY_ACTIVATE;
public static void init() {
KEY_ACTIVATE = new KeyBinding("Активировать Планшет Инженера", Keyboard.KEY_V, "OmniTech & Wither Tools");
ClientRegistry.registerKeyBinding(KEY_ACTIVATE);
MinecraftForge.EVENT_BUS.register(new ClientControls());
}
@SubscribeEvent
public void onKeyInput(InputEvent.KeyInputEvent event) {
if (KEY_ACTIVATE.isPressed() && Minecraft.getMinecraft().player != null) {
RayTraceResult rt = Minecraft.getMinecraft().objectMouseOver;
if (rt != null && rt.typeOfHit == RayTraceResult.Type.BLOCK) {
NetHandler.NET.sendToServer(new NetHandler.MsgTabletKey(true, rt.getBlockPos(), rt.sideHit.getIndex()));
} else {
NetHandler.NET.sendToServer(new NetHandler.MsgTabletKey(false, Minecraft.getMinecraft().player.getPosition(), 1));
}
}
}
@SubscribeEvent
public void onMouse(MouseEvent event) {
if (event.getDwheel() != 0 && Minecraft.getMinecraft().player != null && Minecraft.getMinecraft().player.isSneaking()) {
ItemStack held = Minecraft.getMinecraft().player.getHeldItemMainhand();
if (held.getItem() == OmniTechMod.TABLET) {
event.setCanceled(true);
NetHandler.NET.sendToServer(new NetHandler.MsgScroll(event.getDwheel() {G} 0 ? -1 : 1));
}
}
}
}
''')
w("src/main/java/com/omnitech/mod/network/NetHandler.java", '''
package com.omnitech.mod.network;
import com.omnitech.mod.OmniConfig;
import com.omnitech.mod.OmniTechMod;
import com.omnitech.mod.items.ItemEngineerTablet;
import com.omnitech.mod.tiles.TileCulinaryVendor;
import io.netty.buffer.ByteBuf;
import net.minecraft.entity.player.EntityPlayerMP;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.EnumFacing;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.TextComponentString;
import net.minecraftforge.fml.common.network.NetworkRegistry;
import net.minecraftforge.fml.common.network.simpleimpl.*;
import net.minecraftforge.fml.relauncher.Side;
import java.util.List;
public class NetHandler {
public static final SimpleNetworkWrapper NET = NetworkRegistry.INSTANCE.newSimpleChannel("omnitech_net");
public static void init() {
NET.registerMessage(ScrollHandler.class, MsgScroll.class, 0, Side.SERVER);
NET.registerMessage(KeyHandler.class, MsgTabletKey.class, 1, Side.SERVER);
NET.registerMessage(VendorHandler.class, MsgVendorAction.class, 2, Side.SERVER);
}
public static class MsgScroll implements IMessage {
public int dir;
public MsgScroll() {}
public MsgScroll(int dir) { this.dir = dir; }
@Override public void fromBytes(ByteBuf buf) { dir = buf.readInt(); }
@Override public void toBytes(ByteBuf buf) { buf.writeInt(dir); }
}
public static class ScrollHandler implements IMessageHandler{L}MsgScroll, IMessage{G} {
@Override
public IMessage onMessage(MsgScroll msg, MessageContext ctx) {
EntityPlayerMP p = ctx.getServerHandler().player;
p.getServerWorld().addScheduledTask(() -{G} {
ItemStack stack = ItemEngineerTablet.findTablet(p);
if (!stack.isEmpty()) {
List{L}String{G} mods = ItemEngineerTablet.getModules(stack);
if (!mods.isEmpty()) {
NBTTagCompound nbt = stack.getTagCompound();
int next = (nbt.getInteger("ActiveIdx") + msg.dir + mods.size()) % mods.size();
nbt.setInteger("ActiveIdx", next);
p.sendStatusMessage(new TextComponentString(OmniConfig.getModeColor() + "{B1}Режим: " + ItemEngineerTablet.getTitle(mods.get(next)) + "{B2}"), true);
}
}
});
return null;
}
}
public static class MsgTabletKey implements IMessage {
public boolean hitBlock;
public BlockPos pos;
public int side;
public MsgTabletKey() {}
public MsgTabletKey(boolean hit, BlockPos pos, int side) { this.hitBlock = hit; this.pos = pos; this.side = side; }
@Override public void fromBytes(ByteBuf buf) { hitBlock = buf.readBoolean(); pos = BlockPos.fromLong(buf.readLong()); side = buf.readInt(); }
@Override public void toBytes(ByteBuf buf) { buf.writeBoolean(hitBlock); buf.writeLong(pos.toLong()); buf.writeInt(side); }
}
public static class KeyHandler implements IMessageHandler{L}MsgTabletKey, IMessage{G} {
@Override
public IMessage onMessage(MsgTabletKey msg, MessageContext ctx) {
EntityPlayerMP p = ctx.getServerHandler().player;
p.getServerWorld().addScheduledTask(() -{G} {
ItemStack stack = ItemEngineerTablet.findTablet(p);
if (!stack.isEmpty()) {
ItemEngineerTablet.triggerAction(p, stack, msg.hitBlock, msg.pos, EnumFacing.getFront(msg.side));
}
});
return null;
}
}
public static class MsgVendorAction implements IMessage {
public BlockPos pos;
public int action;
public MsgVendorAction() {}
public MsgVendorAction(BlockPos pos, int action) { this.pos = pos; this.action = action; }
@Override public void fromBytes(ByteBuf buf) { pos = BlockPos.fromLong(buf.readLong()); action = buf.readInt(); }
@Override public void toBytes(ByteBuf buf) { buf.writeLong(pos.toLong()); buf.writeInt(action); }
}
public static class VendorHandler implements IMessageHandler{L}MsgVendorAction, IMessage{G} {
@Override
public IMessage onMessage(MsgVendorAction msg, MessageContext ctx) {
EntityPlayerMP p = ctx.getServerHandler().player;
p.getServerWorld().addScheduledTask(() -{G} {
if (p.getDistanceSq(msg.pos) {L} 64) {
TileEntity te = p.world.getTileEntity(msg.pos);
if (te instanceof TileCulinaryVendor) ((TileCulinaryVendor) te).handleButton(msg.action);
}
});
return null;
}
}
}
''')