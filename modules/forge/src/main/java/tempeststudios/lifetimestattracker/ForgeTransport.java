package tempeststudios.lifetimestattracker;

import java.util.function.BiConsumer;
import net.minecraft.network.Connection;
import net.minecraft.network.FriendlyByteBuf;

abstract class ForgeTransport implements ServerTracker.Transport {
    BiConsumer<String, String> receive = (id, name) -> {};

    static ForgeTransport create() {
        try {
            Class.forName("net.minecraftforge.network.ChannelBuilder");
            return new ChannelTransport();
        } catch (ClassNotFoundException earlyForge) {
            // The 46/47 adapter is present only in the SRG jar.
            try {
                return (ForgeTransport) Class.forName(ForgeTransport.class.getPackageName() + ".EarlyTransport")
                        .getDeclaredConstructor().newInstance();
            } catch (ReflectiveOperationException failure) {
                throw new IllegalStateException("Cannot load the original Forge channel adapter", failure);
            }
        }
    }

    abstract void register(ServerTracker tracker);
    abstract boolean request(Connection connection, int version);

    record Identity(String world, String name) {
        Identity(FriendlyByteBuf buf) { this(buf.readUtf(256), buf.readUtf(256)); }
        void write(FriendlyByteBuf buf) {
            buf.writeUtf(world, 256);
            buf.writeUtf(name, 256);
        }
    }

    record Versioned(int version, String world, String name) {
        Versioned(FriendlyByteBuf buf) { this(buf.readVarInt(), buf.readUtf(256), buf.readUtf(256)); }
        void write(FriendlyByteBuf buf) {
            buf.writeVarInt(version);
            buf.writeUtf(world, 256);
            buf.writeUtf(name, 256);
        }
    }

    record Request(int version) {
        Request(FriendlyByteBuf buf) { this(buf.readVarInt()); }
        void write(FriendlyByteBuf buf) { buf.writeVarInt(version); }
    }
}
