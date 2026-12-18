package tempeststudios.lifetimestattracker;

import java.util.function.BiConsumer;
import net.minecraft.network.Connection;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.protocol.common.ClientCommonPacketListener;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

abstract class LegacyNetwork implements ServerTracker.Transport {
    BiConsumer<String, String> receive = (id, name) -> {};
    abstract void register(ServerTracker tracker);
    abstract boolean request(ClientCommonPacketListener listener, Connection connection, int version);

    static final ResourceLocation ID = new ResourceLocation("lifetime_stat_tracker", "world_identity_v2");
    static final ResourceLocation QUERY = new ResourceLocation("lifetime_stat_tracker", "world_identity_request");

    record Identity(int version, String world, String display) implements CustomPacketPayload {
        Identity(FriendlyByteBuf buf) {
            this(buf.readVarInt(), buf.readUtf(256), buf.readUtf(256));
        }

        public ResourceLocation id() { return ID; }

        public void write(FriendlyByteBuf buf) {
            buf.writeVarInt(version);
            buf.writeUtf(world, 256);
            buf.writeUtf(display, 256);
        }
    }

    record Query(int version) implements CustomPacketPayload {
        Query(FriendlyByteBuf buf) { this(buf.readVarInt()); }
        public ResourceLocation id() { return QUERY; }
        public void write(FriendlyByteBuf buf) { buf.writeVarInt(version); }
    }
}
