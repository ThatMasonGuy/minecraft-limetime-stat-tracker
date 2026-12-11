/*
 * Headless 26.x compatibility probe. Uses official Minecraft runtime classes,
 * not mocked adapters, but does not launch a game client or server.
 *
 * Compile this alongside the selected 26.x mod sources (or the exact candidate
 * class files) on the Minecraft/Fabric runtime classpath. Run the compiled class
 * on each target runtime separately. Keep full packaged-jar smoke and real
 * client-world tests as separate gates.
 */
import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import it.unimi.dsi.fastutil.objects.Object2IntOpenHashMap;
import net.minecraft.SharedConstants;
import net.minecraft.advancements.Advancement;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.game.ClientboundAwardStatsPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.Bootstrap;
import net.minecraft.stats.Stat;
import net.minecraft.stats.Stats;
import tempeststudios.lifetimestattracker.compat.NetworkPayloadCompat;
import tempeststudios.lifetimestattracker.compat.client.AdvancementIdCompat;
import tempeststudios.lifetimestattracker.compat.client.RegistryKeyCompat;
import tempeststudios.lifetimestattracker.compat.client.StatsPacketCompat;

public final class HeadlessCompatibilityProbe {
    private HeadlessCompatibilityProbe() { }

    public static void main(String[] args) {
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();

        // Exercise the exact stat accessor/registry paths used by client capture.
        Stat<?> jumps = Stats.CUSTOM.get(Stats.JUMP);
        var stats = new Object2IntOpenHashMap<Stat<?>>();
        stats.put(jumps, 17);
        var extracted = StatsPacketCompat.stats(new ClientboundAwardStatsPacket(stats));
        require(extracted.size() == 1 && extracted.getInt(jumps) == 17, "stats packet lost the jump count");
        String type = RegistryKeyCompat.keyString(BuiltInRegistries.STAT_TYPE, jumps.getType(), "unknown_stat_type");
        String value = RegistryKeyCompat.keyString(jumps.getType().getRegistry(), jumps.getValue(), "unknown_value");
        require("minecraft:custom:minecraft:jump".equals(type + ":" + value),
                "stat key fell back to an unstable identifier: " + type + ":" + value);

        // Exercise advancement ID extraction on a Mojang advancement holder.
        Identifier advancementId = Identifier.parse("minecraft:story/mine_stone");
        AdvancementHolder advancement = Advancement.Builder.advancement().build(advancementId);
        require(advancementId.toString().equals(AdvancementIdCompat.idString(advancement)),
                "advancement ID changed");

        // Exercise the actual two world identity codecs and request codec, using
        // Minecraft's RegistryFriendlyByteBuf and real Netty buffers.
        roundTrip("identity v1", NetworkPayloadCompat.WorldIdentityPayload.CODEC,
                new NetworkPayloadCompat.WorldIdentityPayload("server-world", "Test world ☃"));
        roundTrip("identity v2", NetworkPayloadCompat.WorldIdentityV2Payload.CODEC,
                new NetworkPayloadCompat.WorldIdentityV2Payload(1, "world-id", "x".repeat(256)));
        roundTrip("identity request", NetworkPayloadCompat.WorldIdentityRequestPayload.CODEC,
                new NetworkPayloadCompat.WorldIdentityRequestPayload(1));
        System.out.println("LIFETIMESTATTRACKER_HEADLESS_COMPAT_PROBE_PASS stats=true advancement=true codecs=3");
    }

    private static <T> void roundTrip(String label, StreamCodec<RegistryFriendlyByteBuf, T> codec, T expected) {
        ByteBuf raw = Unpooled.buffer();
        try {
            RegistryFriendlyByteBuf buf = new RegistryFriendlyByteBuf(raw, RegistryAccess.EMPTY);
            codec.encode(buf, expected);
            T decoded = codec.decode(buf);
            require(expected.equals(decoded), label + " changed on round trip: " + decoded);
            require(buf.readableBytes() == 0, label + " left unread bytes");
        } finally {
            raw.release();
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }
}
