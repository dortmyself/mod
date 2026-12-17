from mod_part1 import w, draw_art

w("src/main/java/com/omnitech/mod/items/ItemBase.java", '''
package com.omnitech.mod.items;

import com.omnitech.mod.OmniTechMod;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.world.World;
import javax.annotation.Nullable;
import java.util.List;

public class ItemBase extends Item {
    private final String tip;
    public ItemBase(String name, String tip) {
        this.tip = tip;
        setRegistryName(OmniTechMod.MODID, name);
        setUnlocalizedName(name);
        setCreativeTab(OmniTechMod.TAB);
        OmniTechMod.ITEMS.add(this);
    }
    @Override
    public void addInformation(ItemStack stack, @Nullable World world, List{L}String{G} tooltip, ITooltipFlag flag) {
        if (tip != null && !tip.isEmpty()) tooltip.add(tip);
    }
}
''')

w("src/main/java/com/omnitech/mod/items/ItemModule.java", '''
package com.omnitech.mod.items;

import net.minecraft.item.ItemStack;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.world.World;
import javax.annotation.Nullable;
import java.util.List;

public class ItemModule extends ItemBase {
    public final String key;
    public ItemModule(String regName, String key, String label) {
        super(regName, "Плата для Планшета: " + label);
        this.key = key;
    }
    @Override
    public void addInformation(ItemStack stack, @Nullable World world, List{L}String{G} tooltip, ITooltipFlag flag) {
        super.addInformation(stack, world, tooltip, flag);
        tooltip.add("Соедините на верстаке с Планшетом Инженера.");
    }
}
''')

w("src/main/java/com/omnitech/mod/items/ItemGuideBook.java", '''
package com.omnitech.mod.items;

import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.util.ActionResult;
import net.minecraft.util.EnumActionResult;
import net.minecraft.util.EnumHand;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.World;

public class ItemGuideBook extends ItemBase {
    public ItemGuideBook(String name) {
        super(name, "ПКМ — краткая памятка по моду");
        setMaxStackSize(1);
    }
    @Override
    public ActionResult{L}ItemStack{G} onItemRightClick(World world, EntityPlayer player, EnumHand hand) {
        if (!world.isRemote) {
            player.sendMessage(new TextComponentString("§6[OmniTech] §fV — Планшет, Shift+V — привязка, Shift+Колесо — режим. Шкатулка и Амулет работают в Baubles."));
        }
        return new ActionResult{L}ItemStack{G}(EnumActionResult.SUCCESS, player.getHeldItem(hand));
    }
}
''')

w("src/main/java/com/omnitech/mod/items/ItemSilenceAmulet.java", '''
package com.omnitech.mod.items;

import baubles.api.BaubleType;
import baubles.api.IBauble;
import com.omnitech.mod.OmniConfig;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.monster.EntityCreeper;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.world.World;
import java.util.List;

public class ItemSilenceAmulet extends ItemBase implements IBauble {
    public ItemSilenceAmulet(String name) {
        super(name, "Полностью отменяет взрывы криперов рядом");
        setMaxStackSize(1);
    }
    @Override public BaubleType getBaubleType(ItemStack stack) { return BaubleType.AMULET; }
    @Override public void onWornTick(ItemStack stack, EntityLivingBase entity) { suppress(entity.world, entity.posX, entity.posY, entity.posZ); }
    public static void suppress(World world, double x, double y, double z) {
        if (world == null || world.isRemote) return;
        double r = OmniConfig.silenceAmuletRadius;
        List{L}EntityCreeper{G} list = world.getEntitiesWithinAABB(EntityCreeper.class, new AxisAlignedBB(x - r, y - r, z - r, x + r, y + r, z + r));
        for (EntityCreeper c : list) {
            c.setCreeperState(-1);
            c.timeSinceIgnited = 0;
        }
    }
}
''')

w("src/main/java/com/omnitech/mod/items/ItemBaubleBox.java", '''
package com.omnitech.mod.items;

import baubles.api.BaubleType;
import baubles.api.IBauble;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.util.ActionResult;
import net.minecraft.util.EnumActionResult;
import net.minecraft.util.EnumHand;
import net.minecraft.world.World;
import net.minecraftforge.items.ItemStackHandler;

public class ItemBaubleBox extends ItemBase implements IBauble {
    public ItemBaubleBox(String name) {
        super(name, "18 слотов для артефактов (работает в Baubles)");
        setMaxStackSize(1);
    }
    @Override public BaubleType getBaubleType(ItemStack stack) { return BaubleType.TRINKET; }
    @Override
    public ActionResult{L}ItemStack{G} onItemRightClick(World world, EntityPlayer player, EnumHand hand) {
        if (!world.isRemote) player.openGui(OmniTechMod.instance, 1, world, player.getPosition().getX(), player.getPosition().getY(), player.getPosition().getZ());
        return new ActionResult{L}ItemStack{G}(EnumActionResult.SUCCESS, player.getHeldItem(hand));
    }
    @Override
    public void onWornTick(ItemStack stack, EntityLivingBase entity) {
        if (entity.world.isRemote) return;
        ItemStackHandler h = load(stack);
        for (int i = 0; i {L} h.getSlots(); i++) {
            ItemStack inner = h.getStackInSlot(i);
            if (!inner.isEmpty() && inner.getItem() instanceof IBauble) {
                ((IBauble) inner.getItem()).onWornTick(inner, entity);
            }
        }
        save(stack, h);
    }
    public static ItemStackHandler load(ItemStack stack) {
        ItemStackHandler h = new ItemStackHandler(18);
        if (stack.hasTagCompound() && stack.getTagCompound().hasKey("BoxInv")) h.deserializeNBT(stack.getTagCompound().getCompoundTag("BoxInv"));
        return h;
    }
    public static void save(ItemStack stack, ItemStackHandler h) {
        NBTTagCompound tag = stack.hasTagCompound() ? stack.getTagCompound() : new NBTTagCompound();
        tag.setTag("BoxInv", h.serializeNBT());
        stack.setTagCompound(tag);
    }
}
''')

w("src/main/java/com/omnitech/mod/items/ItemEngineerTablet.java", '''
package com.omnitech.mod.items;

import com.omnitech.mod.OmniConfig;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.block.Block;
import net.minecraft.block.state.IBlockState;
import net.minecraft.client.util.ITooltipFlag;
import net.minecraft.entity.Entity;
import net.minecraft.entity.item.EntityItem;
import net.minecraft.entity.item.EntityXPOrb;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.entity.player.EntityPlayerMP;
import net.minecraft.init.Blocks;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.nbt.NBTTagList;
import net.minecraft.nbt.NBTTagString;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.*;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.text.TextComponentString;
import net.minecraft.world.World;
import net.minecraftforge.items.CapabilityItemHandler;
import net.minecraftforge.items.IItemHandler;
import javax.annotation.Nullable;
import java.util.*;

public class ItemEngineerTablet extends ItemBase {
    public ItemEngineerTablet(String name) {
        super(name, "Клавиша V — запуск, Shift+V — привязка, Shift+Колесо — режим");
        setMaxStackSize(1);
    }
    @Override
    public void addInformation(ItemStack stack, @Nullable World world, List{L}String{G} tooltip, ITooltipFlag flag) {
        super.addInformation(stack, world, tooltip, flag);
        List{L}String{G} mods = getModules(stack);
        if (mods.isEmpty()) { tooltip.add("Пустой корпус: добавьте платы на верстаке."); return; }
        int idx = stack.hasTagCompound() ? stack.getTagCompound().getInteger("ActiveIdx") % mods.size() : 0;
        tooltip.add("Режим: " + getTitle(mods.get(idx)));
        tooltip.add("Плат: " + mods.size());
    }
    public static List{L}String{G} getModules(ItemStack stack) {
        List{L}String{G} out = new ArrayList{L}String{G}();
        if (!stack.hasTagCompound()) return out;
        NBTTagList list = stack.getTagCompound().getTagList("Modules", 8);
        for (int i = 0; i {L} list.tagCount(); i++) out.add(list.getStringTagAt(i));
        return out;
    }
    public static void addModule(ItemStack stack, String key) {
        NBTTagCompound tag = stack.hasTagCompound() ? stack.getTagCompound() : new NBTTagCompound();
        NBTTagList list = tag.getTagList("Modules", 8);
        for (int i = 0; i {L} list.tagCount(); i++) if (list.getStringTagAt(i).equals(key)) return;
        list.appendTag(new NBTTagString(key));
        tag.setTag("Modules", list);
        stack.setTagCompound(tag);
    }
    public static String getTitle(String key) {
        switch (key) {
            case "remote_gui": return "Око Доступа";
            case "builder": return "Посох Строителя";
            case "trowel": return "Шпатель";
            case "chrono": return "Хроно-Ускоритель";
            case "magnet": return "Умный Магнит";
            case "ender_dump": return "Эндер-Сброс";
            case "xp_store": return "Сборщик Опыта";
            case "redstone": return "Редстоун-Пульт";
            case "craft": return "Карманный Верстак";
            default: return key;
        }
    }
    public static ItemStack findTablet(EntityPlayer player) {
        for (int i = 0; i {L} player.inventory.getSizeInventory(); i++) {
            ItemStack s = player.inventory.getStackInSlot(i);
            if (!s.isEmpty() && s.getItem() == OmniTechMod.TABLET) return s;
        }
        return ItemStack.EMPTY;
    }
    @Override
public void onUpdate(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
if (world.isRemote || !(entity instanceof EntityPlayer)) return;
if (getModules(stack).contains("magnet")) {
EntityPlayer p = (EntityPlayer) entity;
double r = OmniConfig.magnetRadius;
AxisAlignedBB box = new AxisAlignedBB(p.posX - r, p.posY - r, p.posZ - r, p.posX + r, p.posY + r, p.posZ + r);
for (EntityItem ei : world.getEntitiesWithinAABB(EntityItem.class, box)) {
if (!ei.cannotPickup() && ei.ticksExisted {G} OmniConfig.magnetPickupDelay) {
ei.setPosition(p.posX, p.posY + 0.4, p.posZ);
}
}
for (EntityXPOrb orb : world.getEntitiesWithinAABB(EntityXPOrb.class, box)) {
orb.setPosition(p.posX, p.posY + 0.4, p.posZ);
}
}
}
public static void triggerAction(EntityPlayerMP p, ItemStack stack, boolean hitBlock, BlockPos pos, EnumFacing side) {
List{L}String{G} mods = getModules(stack);
if (mods.isEmpty()) { p.sendStatusMessage(new TextComponentString("§cПланшет пуст — добавьте платы на верстаке."), true); return; }
NBTTagCompound tag = stack.getTagCompound();
int idx = tag.getInteger("ActiveIdx") % mods.size();
String mode = mods.get(idx);
World w = p.world;
if (p.isSneaking() && hitBlock) {
tag.setLong("BoundPos", pos.toLong());
tag.setInteger("BoundDim", w.provider.getDimension());
p.sendStatusMessage(new TextComponentString("§aПривязано: " + pos.getX() + ", " + pos.getY() + ", " + pos.getZ()), true);
return;
}
switch (mode) {
case "craft":
p.openGui(OmniTechMod.instance, 2, w, p.getPosition().getX(), p.getPosition().getY(), p.getPosition().getZ());
break;
case "xp_store":
int stored = tag.getInteger("XP");
if (p.experienceLevel {G} 0 || p.experienceTotal {G} 0) {
int add = p.experienceTotal {G} 0 ? p.experienceTotal : p.experienceLevel * 15;
tag.setInteger("XP", stored + add);
p.addExperienceLevel(-p.experienceLevel - 100);
p.sendStatusMessage(new TextComponentString("§bВ планшете XP: " + (stored + add)), true);
} else if (stored {G} 0) {
p.addExperience(stored);
tag.setInteger("XP", 0);
p.sendStatusMessage(new TextComponentString("§bОпыт возвращён: " + stored), true);
}
break;
case "builder":
if (!hitBlock) return;
IBlockState ref = w.getBlockState(pos);
int r = OmniConfig.builderRadius;
for (int dx = -r; dx {L}= r; dx++) {
for (int dz = -r; dz {L}= r; dz++) {
BlockPos target = pos.add(dx, 0, dz);
if (w.isAirBlock(target) && consumeBlockFromInv(p, ref.getBlock())) {
w.setBlockState(target, ref);
}
}
}
break;
case "trowel":
if (!hitBlock) return;
BlockPos place = pos.offset(side);
if (!w.isAirBlock(place)) return;
List{L}ItemStack{G} pool = new ArrayList{L}ItemStack{G}();
for (int i = 0; i {L} 9; i++) {
ItemStack s = p.inventory.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() instanceof ItemBlock) pool.add(s);
}
if (!pool.isEmpty()) {
ItemStack pick = pool.get(w.rand.nextInt(pool.size()));
Block b = ((ItemBlock) pick.getItem()).getBlock();
w.setBlockState(place, b.getDefaultState());
pick.shrink(1);
}
break;
case "chrono":
if (!hitBlock) return;
IBlockState st = w.getBlockState(pos);
for (int i = 0; i {L} OmniConfig.chronoTicks / 20; i++) st.getBlock().randomTick(w, pos, st, w.rand);
TileEntity te = w.getTileEntity(pos);
if (te instanceof ITickable) for (int i = 0; i {L} 40; i++) ((ITickable) te).update();
p.sendStatusMessage(new TextComponentString("§dВремя ускорено"), true);
break;
case "redstone":
if (!tag.hasKey("BoundPos")) return;
BlockPos bp = BlockPos.fromLong(tag.getLong("BoundPos"));
IBlockState bs = w.getBlockState(bp);
if (bs.getBlock() == Blocks.LEVER) w.setBlockState(bp, bs.cycleProperty(net.minecraft.block.BlockLever.POWERED));
break;
case "ender_dump":
if (!tag.hasKey("BoundPos")) return;
BlockPos dp = BlockPos.fromLong(tag.getLong("BoundPos"));
TileEntity dte = w.getTileEntity(dp);
if (dte != null && dte.hasCapability(CapabilityItemHandler.ITEM_HANDLER_CAPABILITY, EnumFacing.UP)) {
IItemHandler ih = dte.getCapability(CapabilityItemHandler.ITEM_HANDLER_CAPABILITY, EnumFacing.UP);
for (int i = 9; i {L} 36; i++) {
ItemStack s = p.inventory.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() != OmniTechMod.TABLET) {
for (int slot = 0; slot {L} ih.getSlots(); slot++) s = ih.insertItem(slot, s, false);
p.inventory.setInventorySlotContents(i, s);
}
}
p.sendStatusMessage(new TextComponentString("§5Лут сброшен"), true);
}
break;
case "remote_gui":
if (!tag.hasKey("BoundPos")) return;
BlockPos gp = BlockPos.fromLong(tag.getLong("BoundPos"));
IBlockState gs = w.getBlockState(gp);
gs.getBlock().onBlockActivated(w, gp, gs, p, EnumHand.MAIN_HAND, EnumFacing.UP, 0, 0, 0);
break;
case "magnet":
p.sendStatusMessage(new TextComponentString("§bМагнит активен (радиус " + OmniConfig.magnetRadius + ")"), true);
break;
}
}
private static boolean consumeBlockFromInv(EntityPlayer p, Block b) {
for (int i = 0; i {L} p.inventory.getSizeInventory(); i++) {
ItemStack s = p.inventory.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() instanceof ItemBlock && ((ItemBlock) s.getItem()).getBlock() == b) {
s.shrink(1);
return true;
}
}
return false;
}
}
''')
w("src/main/java/com/omnitech/mod/items/RecipeUpgradeTablet.java", '''
package com.omnitech.mod.items;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.inventory.InventoryCrafting;
import net.minecraft.item.ItemStack;
import net.minecraft.item.crafting.IRecipe;
import net.minecraft.util.NonNullList;
import net.minecraft.world.World;
import net.minecraftforge.registries.IForgeRegistryEntry;
public class RecipeUpgradeTablet extends IForgeRegistryEntry.Impl{L}IRecipe{G} implements IRecipe {
@Override
public boolean matches(InventoryCrafting inv, World world) {
int tablets = 0, mods = 0;
for (int i = 0; i {L} inv.getSizeInventory(); i++) {
ItemStack s = inv.getStackInSlot(i);
if (s.isEmpty()) continue;
if (s.getItem() == OmniTechMod.TABLET) tablets++;
else if (s.getItem() instanceof ItemModule) mods++;
else return false;
}
return tablets == 1 && mods {G}= 1;
}
@Override
public ItemStack getCraftingResult(InventoryCrafting inv) {
ItemStack tablet = ItemStack.EMPTY;
for (int i = 0; i {L} inv.getSizeInventory(); i++) {
ItemStack s = inv.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() == OmniTechMod.TABLET) tablet = s.copy();
}
if (tablet.isEmpty()) return ItemStack.EMPTY;
for (int i = 0; i {L} inv.getSizeInventory(); i++) {
ItemStack s = inv.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() instanceof ItemModule) ItemEngineerTablet.addModule(tablet, ((ItemModule) s.getItem()).key);
}
return tablet;
}
@Override public boolean canFit(int w, int h) { return w * h {G}= 2; }
@Override public ItemStack getRecipeOutput() { return new ItemStack(OmniTechMod.TABLET); }
@Override public NonNullList{L}ItemStack{G} getRemainingItems(InventoryCrafting inv) { return NonNullList.withSize(inv.getSizeInventory(), ItemStack.EMPTY); }
}
''')
w("src/main/java/com/omnitech/mod/enchant/EnchantmentSealOfDecay.java", '''
package com.omnitech.mod.enchant;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.enchantment.Enchantment;
import net.minecraft.enchantment.EnumEnchantmentType;
import net.minecraft.inventory.EntityEquipmentSlot;
public class EnchantmentSealOfDecay extends Enchantment {
public EnchantmentSealOfDecay() {
super(Rarity.RARE, EnumEnchantmentType.WEAPON, new EntityEquipmentSlot{B1}EntityEquipmentSlot.MAINHAND{B2});
setRegistryName(OmniTechMod.MODID, "seal_of_decay");
setName("seal_of_decay");
}
@Override public int getMaxLevel() { return 3; }
}
''')
w("src/main/java/com/omnitech/mod/OmniEventHandler.java", '''
package com.omnitech.mod;
import com.omnitech.mod.items.ItemSilenceAmulet;
import net.minecraft.entity.EntityLivingBase;
import net.minecraft.entity.item.EntityItem;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.world.ExplosionEvent;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.common.gameevent.PlayerEvent;
import net.minecraftforge.fml.common.gameevent.TickEvent;
public class OmniEventHandler {
@SubscribeEvent
public void onJoin(PlayerEvent.PlayerLoggedInEvent e) {
if (!e.player.getEntityData().getBoolean("omnitech_guide")) {
e.player.getEntityData().setBoolean("omnitech_guide", true);
e.player.inventory.addItemStackToInventory(new ItemStack(OmniTechMod.GUIDE));
}
}
@SubscribeEvent
public void onExplosion(ExplosionEvent.Start e) {
if (e.getWorld().isRemote) return;
double x = e.getExplosion().getPosition().x, y = e.getExplosion().getPosition().y, z = e.getExplosion().getPosition().z;
double r = OmniConfig.silenceAmuletRadius;
for (EntityPlayer p : e.getWorld().playerEntities) {
if (p.getDistanceSq(x, y, z) {L}= r * r && hasAmulet(p)) {
e.setCanceled(true);
return;
}
}
}
@SubscribeEvent
public void onTick(TickEvent.PlayerTickEvent e) {
if (e.phase == TickEvent.Phase.END && !e.player.world.isRemote && hasAmulet(e.player)) {
ItemSilenceAmulet.suppress(e.player.world, e.player.posX, e.player.posY, e.player.posZ);
}
}
@SubscribeEvent
public void onDeath(LivingDeathEvent e) {
if (e.getEntity().world.isRemote || !(e.getSource().getTrueSource() instanceof EntityPlayer)) return;
EntityPlayer p = (EntityPlayer) e.getSource().getTrueSource();
EntityLivingBase target = e.getEntityLiving();
if (target.getMaxHealth() {L} OmniConfig.decayMinMobHp) return;
int lvl = net.minecraft.enchantment.EnchantmentHelper.getEnchantmentLevel(OmniTechMod.SEAL_OF_DECAY, p.getHeldItemMainhand());
if (lvl {L}= 0) return;
int req = lvl == 1 ? OmniConfig.decayKillsLvl1 : (lvl == 2 ? OmniConfig.decayKillsLvl2 : OmniConfig.decayKillsLvl3);
int cnt = p.getEntityData().getInteger("decay_kills") + 1;
if (cnt {G}= req) {
cnt = 0;
target.world.spawnEntity(new EntityItem(target.world, target.posX, target.posY, target.posZ, new ItemStack(OmniTechMod.WITHER_ESSENCE)));
}
p.getEntityData().setInteger("decay_kills", cnt);
}
private boolean hasAmulet(EntityPlayer p) {
for (int i = 0; i {L} p.inventory.getSizeInventory(); i++) {
ItemStack s = p.inventory.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() == OmniTechMod.SILENCE_AMULET) return true;
}
return false;
}
}
''')
w("src/main/java/com/omnitech/mod/world/WorldGenWitherOre.java", '''
package com.omnitech.mod.world;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraft.world.chunk.IChunkProvider;
import net.minecraft.world.gen.IChunkGenerator;
import net.minecraft.world.gen.feature.WorldGenMinable;
import net.minecraftforge.fml.common.IWorldGenerator;
import java.util.Random;
public class WorldGenWitherOre implements IWorldGenerator {
@Override
public void generate(Random rnd, int cx, int cz, World w, IChunkGenerator gen, IChunkProvider prov) {
if (w.provider.getDimension() == 0) {
WorldGenMinable g = new WorldGenMinable(OmniTechMod.WITHER_ORE.getDefaultState(), 5);
for (int i = 0; i {L} 4; i++) {
BlockPos pos = new BlockPos(cx * 16 + rnd.nextInt(16), 5 + rnd.nextInt(18), cz * 16 + rnd.nextInt(16));
g.generate(w, rnd, pos);
}
} else if (w.provider.getDimension() == -1) {
WorldGenMinable g = new WorldGenMinable(OmniTechMod.NETHER_WITHER_ORE.getDefaultState(), 6, net.minecraft.block.state.pattern.BlockMatcher.forBlock(net.minecraft.init.Blocks.NETHERRACK));
for (int i = 0; i {L} 6; i++) {
BlockPos pos = new BlockPos(cx * 16 + rnd.nextInt(16), 10 + rnd.nextInt(105), cz * 16 + rnd.nextInt(16));
g.generate(w, rnd, pos);
}
}
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockBase.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.block.Block;
import net.minecraft.block.material.Material;
public class BlockBase extends Block {
public BlockBase(String name, Material mat, float hardness) {
super(mat);
setRegistryName(OmniTechMod.MODID, name);
setUnlocalizedName(name);
setHardness(hardness);
setCreativeTab(OmniTechMod.TAB);
OmniTechMod.BLOCKS.add(this);
}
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
private final boolean nether;
public BlockWitherOre(String name, boolean nether) {
super(name, Material.ROCK, 4.0F);
this.nether = nether;
}
@Override public Item getItemDropped(IBlockState state, Random rand, int fortune) { return OmniTechMod.WITHER_ESSENCE; }
@Override public int quantityDroppedWithBonus(int fortune, Random random) {
return (nether ? 2 : 1) + random.nextInt(fortune + 1);
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockIronObsidian.java", '''
package com.omnitech.mod.blocks;
import net.minecraft.block.material.Material;
import net.minecraft.entity.Entity;
import net.minecraft.entity.boss.EntityWither;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Explosion;
public class BlockIronObsidian extends BlockBase {
public BlockIronObsidian(String name) {
super(name, Material.ROCK, 50.0F);
setResistance(6000000.0F);
}
@Override public boolean canEntityDestroy(net.minecraft.block.state.IBlockState state, net.minecraft.world.IBlockAccess world, BlockPos pos, Entity entity) {
return !(entity instanceof EntityWither);
}
@Override public boolean canDropFromExplosion(Explosion explosionIn) { return false; }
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
public BlockEnderAnchor(String name) { super(name, Material.IRON, 5.0F); }
@Override public boolean hasTileEntity(IBlockState state) { return true; }
@Nullable @Override public TileEntity createTileEntity(World world, IBlockState state) { return new TileEnderAnchor(); }
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockPhytoIncubator.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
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
@Override
public boolean onBlockActivated(World w, BlockPos pos, IBlockState s, EntityPlayer p, EnumHand h, EnumFacing f, float hx, float hy, float hz) {
if (!w.isRemote) p.openGui(OmniTechMod.instance, 3, w, pos.getX(), pos.getY(), pos.getZ());
return true;
}
}
''')
w("src/main/java/com/omnitech/mod/blocks/BlockCulinaryVendor.java", '''
package com.omnitech.mod.blocks;
import com.omnitech.mod.OmniTechMod;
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
@Override
public boolean onBlockActivated(World w, BlockPos pos, IBlockState s, EntityPlayer p, EnumHand h, EnumFacing f, float hx, float hy, float hz) {
if (!w.isRemote) p.openGui(OmniTechMod.instance, 4, w, pos.getX(), pos.getY(), pos.getZ());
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
import net.minecraft.entity.boss.EntityWither;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.math.AxisAlignedBB;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.Explosion;
import net.minecraft.world.IBlockAccess;
import javax.annotation.Nullable;
public class BlockScarecrow extends BlockBase {
public BlockScarecrow(String name) {
super(name, Material.WOOD, 50.0F);
setResistance(6000000.0F);
}
@Override public boolean isOpaqueCube(IBlockState state) { return false; }
@Override public boolean isFullCube(IBlockState state) { return false; }
@Override public AxisAlignedBB getBoundingBox(IBlockState state, IBlockAccess source, BlockPos pos) {
return new AxisAlignedBB(0.375, 0, 0.375, 0.625, 2.0, 0.625);
}
@Override public boolean hasTileEntity(IBlockState state) { return true; }
@Nullable @Override public TileEntity createTileEntity(net.minecraft.world.World world, IBlockState state) { return new TileScarecrow(); }
@Override public boolean canEntityDestroy(IBlockState state, IBlockAccess world, BlockPos pos, Entity entity) { return !(entity instanceof EntityWither); }
@Override public boolean canDropFromExplosion(Explosion explosionIn) { return false; }
}
''')
w("src/main/java/com/omnitech/mod/tiles/TileEnderAnchor.java", '''
package com.omnitech.mod.tiles;
import com.omnitech.mod.OmniConfig;
import com.omnitech.mod.OmniTechMod;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ITickable;
import net.minecraft.util.math.ChunkPos;
import net.minecraftforge.common.ForgeChunkManager;
public class TileEnderAnchor extends TileEntity implements ITickable {
private ForgeChunkManager.Ticket ticket;
private int timer = 0;
@Override
public void update() {
if (world.isRemote || timer++ % 20 != 0) return;
if (ticket == null) {
ticket = ForgeChunkManager.requestTicket(OmniTechMod.instance, world, ForgeChunkManager.Type.NORMAL);
if (ticket != null) ticket.getModData().setLong("pos", pos.toLong());
}
if (ticket != null) {
int r = OmniConfig.chunkLoaderRadius;
int cx = pos.getX() {G}{G} 4, cz = pos.getZ() {G}{G} 4;
for (int dx = -r; dx {L}= r; dx++) {
for (int dz = -r; dz {L}= r; dz++) {
ChunkPos cp = new ChunkPos(cx + dx, cz + dz);
ForgeChunkManager.forceChunk(ticket, cp);
world.getChunkProvider().provideChunk(cp.x, cp.z);
}
}
}
}
@Override public void invalidate() {
super.invalidate();
if (ticket != null) { ForgeChunkManager.releaseTicket(ticket); ticket = null; }
}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TileScarecrow.java", '''
package com.omnitech.mod.tiles;
import com.omnitech.mod.OmniConfig;
import net.minecraft.entity.monster.EntityMob;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ITickable;
import net.minecraft.util.math.AxisAlignedBB;
public class TileScarecrow extends TileEntity implements ITickable {
@Override
public void update() {
if (world.isRemote || world.getTotalWorldTime() % 10 != 0) return;
double r = OmniConfig.scarecrowRadius;
AxisAlignedBB box = new AxisAlignedBB(pos.getX() - r, pos.getY() - r, pos.getZ() - r, pos.getX() + r, pos.getY() + r, pos.getZ() + r);
for (EntityMob m : world.getEntitiesWithinAABB(EntityMob.class, box)) {
m.getNavigator().tryMoveToXYZ(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 1.15D);
}
}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TilePhytoIncubator.java", '''
package com.omnitech.mod.tiles;
import com.omnitech.mod.OmniConfig;
import net.minecraft.init.Items;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ITickable;
import net.minecraftforge.items.ItemStackHandler;
public class TilePhytoIncubator extends TileEntity implements ITickable {
public final ItemStackHandler seeds = new ItemStackHandler(9) {
@Override public int getSlotLimit(int slot) { return OmniConfig.phytoMaxSeeds; }
};
public final ItemStackHandler output = new ItemStackHandler(9);
public int progress = 0;
@Override
public void update() {
if (world.isRemote) return;
boolean anySeed = false;
for (int i = 0; i {L} 9; i++) if (!seeds.getStackInSlot(i).isEmpty()) { anySeed = true; break; }
if (!anySeed) { progress = 0; return; }
progress++;
int max = OmniConfig.phytoGrowTicks;
if (progress {G}= max) {
progress = 0;
for (int i = 0; i {L} 9; i++) {
ItemStack s = seeds.getStackInSlot(i);
if (!s.isEmpty()) {
ItemStack crop = new ItemStack(Items.WHEAT);
for (int o = 0; o {L} 9; o++) crop = output.insertItem(o, crop, false);
}
}
markDirty();
}
}
@Override public NBTTagCompound writeToNBT(NBTTagCompound tag) {
super.writeToNBT(tag);
tag.setTag("Seeds", seeds.serializeNBT());
tag.setTag("Out", output.serializeNBT());
tag.setInteger("Prog", progress);
return tag;
}
@Override public void readFromNBT(NBTTagCompound tag) {
super.readFromNBT(tag);
seeds.deserializeNBT(tag.getCompoundTag("Seeds"));
output.deserializeNBT(tag.getCompoundTag("Out"));
progress = tag.getInteger("Prog");
}
}
''')
w("src/main/java/com/omnitech/mod/tiles/TileCulinaryVendor.java", '''
package com.omnitech.mod.tiles;
import com.omnitech.mod.OmniConfig;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NBTTagCompound;
import net.minecraft.tileentity.TileEntity;
import net.minecraftforge.items.ItemStackHandler;
import java.util.Arrays;
import java.util.List;
public class TileCulinaryVendor extends TileEntity {
public static class Offer {
public final ItemStack out;
public final Item payItem;
public final int payMeta;
public final int payCount;
public Offer(Item out, int outMeta, int outCount, Item payItem, int payMeta, int payCount) {
this.out = new ItemStack(out, outCount, outMeta);
this.payItem = payItem; this.payMeta = payMeta; this.payCount = payCount;
}
}
public static final List{L}Offer{G} OFFERS = Arrays.asList(
new Offer(Items.MELON, 0, 6, Item.getItemFromBlock(Blocks.DIRT), 0, 8),
new Offer(Items.APPLE, 0, 3, Item.getItemFromBlock(Blocks.COBBLESTONE), 0, 4),
new Offer(Items.CARROT, 0, 4, Item.getItemFromBlock(Blocks.GRAVEL), 0, 6),
new Offer(Items.BEETROOT, 0, 4, Items.FLINT, 0, 4),
new Offer(Items.POTATO, 0, 4, Item.getItemFromBlock(Blocks.SANDSTONE), 0, 8),
new Offer(Items.BREAD, 0, 2, Items.COAL, 0, 6),
new Offer(Items.BAKED_POTATO, 0, 2, Items.COAL, 0, 6),
new Offer(Items.COOKIE, 0, 8, Items.REDSTONE, 0, 8),
new Offer(Items.FISH, 2, 3, Items.STRING, 0, 4),
new Offer(Items.FISH, 3, 1, Items.SPIDER_EYE, 0, 4),
new Offer(Items.COOKED_FISH, 0, 2, Items.IRON_INGOT, 0, 2),
new Offer(Items.COOKED_FISH, 1, 2, Items.IRON_INGOT, 0, 2),
new Offer(Items.COOKED_RABBIT, 0, 2, Items.BONE, 0, 4),
new Offer(Items.COOKED_CHICKEN, 0, 2, Items.IRON_INGOT, 0, 3),
new Offer(Items.COOKED_MUTTON, 0, 2, Items.IRON_INGOT, 0, 4),
new Offer(Items.COOKED_PORKCHOP, 0, 2, Items.IRON_INGOT, 0, 4),
new Offer(Items.COOKED_BEEF, 0, 2, Items.IRON_INGOT, 0, 5),
new Offer(Items.MILK_BUCKET, 0, 1, Items.IRON_INGOT, 0, 3),
new Offer(Items.BEETROOT_SOUP, 0, 1, Items.DYE, 4, 6),
new Offer(Items.MUSHROOM_STEW, 0, 1, Items.GUNPOWDER, 0, 4),
new Offer(Items.PUMPKIN_PIE, 0, 2, Items.GLOWSTONE_DUST, 0, 6),
new Offer(Items.RABBIT_STEW, 0, 1, Items.QUARTZ, 0, 4),
new Offer(Items.CHORUS_FRUIT, 0, 4, Items.ENDER_PEARL, 0, 2),
new Offer(Items.REEDS, 0, 6, Items.SLIME_BALL, 0, 4),
new Offer(Items.GOLDEN_CARROT, 0, 2, Items.GOLD_INGOT, 0, 4),
new Offer(Items.SPECKLED_MELON, 0, 2, Items.GOLD_INGOT, 0, 3),
new Offer(Items.CAKE, 0, 1, Items.EMERALD, 0, 3),
new Offer(Items.POTIONITEM, 0, 1, Items.BLAZE_ROD, 0, 2),
new Offer(Items.GOLDEN_APPLE, 0, 1, Items.DIAMOND, 0, 2),
new Offer(Items.GOLDEN_APPLE, 1, 1, Items.NETHER_STAR, 0, 1)
);
public final ItemStackHandler pay = new ItemStackHandler(2);
public final ItemStackHandler out = new ItemStackHandler(4);
public int index = 0;
public void handleButton(int action) {
if (action == 0) index = (index - 1 + OFFERS.size()) % OFFERS.size();
else if (action == 1) index = (index + 1) % OFFERS.size();
else if (action == 2) buy(1);
else if (action == 3) buy(8);
markDirty();
}
private void buy(int mult) {
Offer o = OFFERS.get(index);
int cost = Math.max(1, (int) Math.round(o.payCount * OmniConfig.vendorPriceMult * mult));
int have = 0;
for (int i = 0; i {L} 2; i++) {
ItemStack s = pay.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() == o.payItem && s.getMetadata() == o.payMeta) have += s.getCount();
}
if (have {L} cost) return;
int rem = cost;
for (int i = 0; i {L} 2 && rem {G} 0; i++) {
ItemStack s = pay.getStackInSlot(i);
if (!s.isEmpty() && s.getItem() == o.payItem && s.getMetadata() == o.payMeta) {
int take = Math.min(s.getCount(), rem);
s.shrink(take);
rem -= take;
}
}
ItemStack give = o.out.copy();
give.setCount(o.out.getCount() * mult);
for (int i = 0; i {L} 4; i++) give = out.insertItem(i, give, false);
}
@Override public NBTTagCompound writeToNBT(NBTTagCompound tag) {
super.writeToNBT(tag);
tag.setTag("Pay", pay.serializeNBT());
tag.setTag("Out", out.serializeNBT());
tag.setInteger("Idx", index);
return tag;
}
@Override public void readFromNBT(NBTTagCompound tag) {
super.readFromNBT(tag);
pay.deserializeNBT(tag.getCompoundTag("Pay"));
out.deserializeNBT(tag.getCompoundTag("Out"));
index = tag.getInteger("Idx");
}
}
''')
w("src/main/java/com/omnitech/mod/gui/GuiHandler.java", '''
package com.omnitech.mod.gui;
import com.omnitech.mod.items.ItemBaubleBox;
import com.omnitech.mod.network.NetHandler;
import com.omnitech.mod.tiles.TileCulinaryVendor;
import com.omnitech.mod.tiles.TilePhytoIncubator;
import net.minecraft.client.gui.GuiButton;
import net.minecraft.client.gui.inventory.GuiContainer;
import net.minecraft.client.renderer.GlStateManager;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.entity.player.InventoryPlayer;
import net.minecraft.inventory.Container;
import net.minecraft.inventory.ContainerWorkbench;
import net.minecraft.inventory.Slot;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import net.minecraftforge.items.ItemStackHandler;
import net.minecraftforge.items.SlotItemHandler;
import net.minecraftforge.fml.common.network.IGuiHandler;
import javax.annotation.Nullable;
import java.io.IOException;
public class GuiHandler implements IGuiHandler {
@Nullable @Override
public Object getServerGuiElement(int id, EntityPlayer p, World w, int x, int y, int z) {
BlockPos pos = new BlockPos(x, y, z);
if (id == 1) return new BoxContainer(p.inventory, p.getHeldItemMainhand());
if (id == 2) return new ContainerWorkbench(p.inventory, w, pos);
if (id == 3) return new PhytoContainer(p.inventory, (TilePhytoIncubator) w.getTileEntity(pos));
if (id == 4) return new VendorContainer(p.inventory, (TileCulinaryVendor) w.getTileEntity(pos));
return null;
}
@Nullable @Override
public Object getClientGuiElement(int id, EntityPlayer p, World w, int x, int y, int z) {
BlockPos pos = new BlockPos(x, y, z);
if (id == 1) return new BoxGui(p.inventory, p.getHeldItemMainhand());
if (id == 2) return new net.minecraft.client.gui.GuiCrafting(p.inventory, w, pos);
if (id == 3) return new PhytoGui(p.inventory, (TilePhytoIncubator) w.getTileEntity(pos));
if (id == 4) return new VendorGui(p.inventory, (TileCulinaryVendor) w.getTileEntity(pos));
return null;
}
public static class BaseContainer extends Container {
private final int invStart;
public BaseContainer(InventoryPlayer inv, int invStart) { this.invStart = invStart; }
@Override public boolean canInteractWith(EntityPlayer p) { return true; }
@Override public ItemStack transferStackInSlot(EntityPlayer p, int idx) {
Slot slot = inventorySlots.get(idx);
if (slot == null || !slot.getHasStack()) return ItemStack.EMPTY;
ItemStack stack = slot.getStack(), copy = stack.copy();
if (idx {L} invStart) {
if (!mergeItemStack(stack, invStart, inventorySlots.size(), true)) return ItemStack.EMPTY;
} else if (!mergeItemStack(stack, 0, invStart, false)) return ItemStack.EMPTY;
if (stack.isEmpty()) slot.putStack(ItemStack.EMPTY); else slot.onSlotChanged();
return copy;
}
}
public static class BoxContainer extends BaseContainer {
private final ItemStack box;
private final ItemStackHandler h;
public BoxContainer(InventoryPlayer inv, ItemStack box) {
super(inv, 18);
this.box = box; this.h = ItemBaubleBox.load(box);
for (int i = 0; i {L} 18; i++) addSlotToContainer(new SlotItemHandler(h, i, 8 + (i % 9) * 18, 18 + (i / 9) * 18));
addInv(inv, 68);
}
@Override public void onContainerClosed(EntityPlayer p) { super.onContainerClosed(p); ItemBaubleBox.save(box, h); }
private void addInv(InventoryPlayer inv, int y) {
for (int r = 0; r {L} 3; r++) for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(inv, c + r * 9 + 9, 8 + c * 18, y + r * 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(inv, c, 8 + c * 18, y + 58));
}
}
public static class BoxGui extends GuiContainer {
public BoxGui(InventoryPlayer inv, ItemStack box) { super(new BoxContainer(inv, box)); ySize = 166; }
@Override protected void drawGuiContainerBackgroundLayer(float pt, int mx, int my) {
GlStateManager.color(1, 1, 1, 1);
drawRect(guiLeft, guiTop, guiLeft + xSize, guiTop + ySize, 0xFF221B2E);
drawRect(guiLeft + 6, guiTop + 16, guiLeft + 170, guiTop + 54, 0xFF6A2C91);
}
}
public static class PhytoContainer extends BaseContainer {
public PhytoContainer(InventoryPlayer inv, TilePhytoIncubator te) {
super(inv, 18);
for (int i = 0; i {L} 9; i++) addSlotToContainer(new SlotItemHandler(te.seeds, i, 8 + i * 18, 22));
for (int i = 0; i {L} 9; i++) addSlotToContainer(new SlotItemHandler(te.output, i, 8 + i * 18, 66));
for (int r = 0; r {L} 3; r++) for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(inv, c + r * 9 + 9, 8 + c * 18, 98 + r * 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(inv, c, 8 + c * 18, 156));
}
}
public static class PhytoGui extends GuiContainer {
private final TilePhytoIncubator te;
public PhytoGui(InventoryPlayer inv, TilePhytoIncubator te) { super(new PhytoContainer(inv, te)); this.te = te; ySize = 192; }
@Override protected void drawGuiContainerBackgroundLayer(float pt, int mx, int my) {
drawRect(guiLeft, guiTop, guiLeft + xSize, guiTop + ySize, 0xFF1D2421);
drawRect(guiLeft + 6, guiTop + 20, guiLeft + 170, guiTop + 40, 0xFF2E7D32);
int w = (int) ((te.progress / (float) Math.max(1, com.omnitech.mod.OmniConfig.phytoGrowTicks)) * 160);
drawRect(guiLeft + 8, guiTop + 46, guiLeft + 8 + w, guiTop + 54, 0xFF66BB6A);
drawRect(guiLeft + 6, guiTop + 64, guiLeft + 170, guiTop + 84, 0xFFF9A825);
}
}
public static class VendorContainer extends BaseContainer {
public VendorContainer(InventoryPlayer inv, TileCulinaryVendor te) {
super(inv, 6);
addSlotToContainer(new SlotItemHandler(te.pay, 0, 26, 56));
addSlotToContainer(new SlotItemHandler(te.pay, 1, 44, 56));
for (int i = 0; i {L} 4; i++) addSlotToContainer(new SlotItemHandler(te.out, i, 116 + (i % 2) * 18, 47 + (i / 2) * 18));
for (int r = 0; r {L} 3; r++) for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(inv, c + r * 9 + 9, 8 + c * 18, 98 + r * 18));
for (int c = 0; c {L} 9; c++) addSlotToContainer(new Slot(inv, c, 8 + c * 18, 156));
}
}
public static class VendorGui extends GuiContainer {
private final TileCulinaryVendor te;
public VendorGui(InventoryPlayer inv, TileCulinaryVendor te) { super(new VendorContainer(inv, te)); this.te = te; ySize = 192; }
@Override public void initGui() {
super.initGui();
buttonList.add(new GuiButton(0, guiLeft + 8, guiTop + 14, 44, 18, "{L} Пред."));
buttonList.add(new GuiButton(1, guiLeft + 124, guiTop + 14, 48, 18, "След. {G}"));
buttonList.add(new GuiButton(2, guiLeft + 66, guiTop + 42, 44, 16, "1x"));
buttonList.add(new GuiButton(3, guiLeft + 66, guiTop + 62, 44, 16, "8x"));
}
@Override protected void actionPerformed(GuiButton b) throws IOException {
NetHandler.NET.sendToServer(new NetHandler.MsgVendorAction(te.getPos(), b.id));
}
@Override protected void drawGuiContainerBackgroundLayer(float pt, int mx, int my) {
drawRect(guiLeft, guiTop, guiLeft + xSize, guiTop + ySize, 0xFF242830);
TileCulinaryVendor.Offer o = TileCulinaryVendor.OFFERS.get(te.index);
fontRenderer.drawString(o.out.getDisplayName() + " x" + o.out.getCount() + " (" + o.payCount + "x)", guiLeft + 54, guiTop + 18, 0xFFFFFF);
}
}
}
''')
for name, col in [("engineer_tablet", (50, 190, 230)), ("silence_amulet", (140, 60, 210)), ("bauble_box", (110, 50, 170))]:
kind = "tablet" if "tablet" in name else ("amulet" if "amulet" in name else "box")
draw_art(f"src/main/resources/assets/omnitech/textures/items/{name}.png", kind, col)
w(f"src/main/resources/assets/omnitech/models/item/{name}.json", '{"parent":"item/generated","textures":{"layer0":"omnitech:items/' + name + '"}}')
for mod in ["remote_gui", "builder", "trowel", "chrono", "magnet", "ender_dump", "xp_store", "redstone", "craft"]:
draw_art(f"src/main/resources/assets/omnitech/textures/items/mod_{mod}.png", "module", (80, 200, 240))
w(f"src/main/resources/assets/omnitech/models/item/mod_{mod}.json", '{"parent":"item/generated","textures":{"layer0":"omnitech:items/mod_' + mod + '"}}')
draw_art("src/main/resources/assets/omnitech/textures/items/guide_book.png", "book", (140, 80, 35))
w("src/main/resources/assets/omnitech/models/item/guide_book.json", '{"parent":"item/generated","textures":{"layer0":"omnitech:items/guide_book"}}')
draw_art("src/main/resources/assets/omnitech/textures/items/wither_essence.png", "essence", (60, 60, 75))
w("src/main/resources/assets/omnitech/models/item/wither_essence.json", '{"parent":"item/generated","textures":{"layer0":"omnitech:items/wither_essence"}}')
draw_art("src/main/resources/assets/omnitech/textures/blocks/wither_ore.png", "stone_ore", (120, 120, 120))
draw_art("src/main/resources/assets/omnitech/textures/blocks/nether_wither_ore.png", "nether_ore", (110, 32, 32))
draw_art("src/main/resources/assets/omnitech/textures/blocks/wither_essence_block.png", "essence_block", (45, 45, 55))
draw_art("src/main/resources/assets/omnitech/textures/blocks/iron_obsidian.png", "machine", (30, 28, 42))
draw_art("src/main/resources/assets/omnitech/textures/blocks/ender_anchor.png", "machine", (60, 35, 110))
draw_art("src/main/resources/assets/omnitech/textures/blocks/phyto_incubator.png", "machine", (45, 130, 65))
draw_art("src/main/resources/assets/omnitech/textures/blocks/culinary_vendor.png", "machine", (190, 120, 45))
draw_art("src/main/resources/assets/omnitech/textures/blocks/scarecrow_pole.png", "pole", (20, 20, 24))
draw_art("src/main/resources/assets/omnitech/textures/blocks/scarecrow_head.png", "pumpkin_face", (215, 115, 20))
for blk in ["wither_ore", "nether_wither_ore", "wither_essence_block", "iron_obsidian", "ender_anchor", "phyto_incubator", "culinary_vendor"]:
w(f"src/main/resources/assets/omnitech/blockstates/{blk}.json", '{"variants":{"normal":{"model":"omnitech:' + blk + '"}}}')
w(f"src/main/resources/assets/omnitech/models/block/{blk}.json", '{"parent":"block/cube_all","textures":{"all":"omnitech:blocks/' + blk + '"}}')
w(f"src/main/resources/assets/omnitech/models/item/{blk}.json", '{"parent":"omnitech:block/' + blk + '"}')
w("src/main/resources/assets/omnitech/blockstates/grim_scarecrow.json", '{"variants":{"normal":{"model":"omnitech:grim_scarecrow"}}}')
w("src/main/resources/assets/omnitech/models/block/grim_scarecrow.json", '''
{"textures":{"pole":"omnitech:blocks/scarecrow_pole","head
":"omnitech:blocks/scarecrow_head"},
"elements":[
{"from":[6,0,6],"to":[10,16,10],"faces":{"down":{"texture":"#pole"},"up":{"texture":"#pole"},"north":{"texture":"#pole"},"south":{"texture":"#pole"},"west":{"texture":"#pole"},"east":{"texture":"#pole"}}},
{"from":[0,16,0],"to":[16,32,16],"faces":{"down":{"texture":"#head"},"up":{"texture":"#head"},"north":{"texture":"#head"},"south":{"texture":"#head"},"west":{"texture":"#head"},"east":{"texture":"#head"}}}
]}
''')
w("src/main/resources/assets/omnitech/models/item/grim_scarecrow.json", '{"parent":"omnitech:block/grim_scarecrow"}')
w("src/main/resources/mcmod.info", '[{"modid":"omnitech","name":"OmniTech & Wither Tools","version":"2.0","mcversion":"1.12.2"}]')
w("src/main/resources/assets/omnitech/lang/ru_ru.lang", '''
itemGroup.omnitech=OmniTech & Wither Tools
item.engineer_tablet.name=Модульный Планшет Инженера
item.guide_book.name=Книга Инженера
item.wither_essence.name=Эссенция Иссушения
item.silence_amulet.name=Амулет Подавления
item.bauble_box.name=Эндер-Шкатулка
item.mod_remote_gui.name=Плата: Око Доступа
item.mod_builder.name=Плата: Посох Строителя
item.mod_trowel.name=Плата: Шпатель
item.mod_chrono.name=Плата: Хроно-Ускоритель
item.mod_magnet.name=Плата: Умный Магнит
item.mod_ender_dump.name=Плата: Эндер-Сброс
item.mod_xp_store.name=Плата: Сборщик Опыта
item.mod_redstone.name=Плата: Редстоун-Пульт
item.mod_craft.name=Плата: Карманный Верстак
tile.ender_anchor.name=Эндер-Якорь
tile.phyto_incubator.name=Фито-Инкубатор
tile.culinary_vendor.name=Кулинарный Автомат
tile.wither_ore.name=Руда Иссушения
tile.nether_wither_ore.name=Адская Руда Иссушения
tile.wither_essence_block.name=Блок Эссенции Иссушения
tile.iron_obsidian.name=Железный Обсидиан
tile.grim_scarecrow.name=Тотем Искажения Душ
enchantment.seal_of_decay=Печать Разложения
''')
