package tempeststudios.lifetimestattracker;

import java.util.function.BiConsumer;
import net.minecraft.network.Connection;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.ChannelBuilder;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.SimpleChannel;
import net.minecraftforge.server.ServerLifecycleHooks;

final class ForgeTransport implements ServerTracker.Transport {
    private record Identity(String world, String name) {}
    private record Versioned(int version, String world, String name) {}
    private record Request(int version) {}

    private static SimpleChannel channel(String path) {
        return ChannelBuilder.named("lifetime_stat_tracker:" + path).networkProtocolVersion(1).optional().simpleChannel();
    }

    private final SimpleChannel legacy = channel("world_identity");
    private final SimpleChannel current = channel("world_identity_v2");
    private final SimpleChannel query = channel("world_identity_request");
    BiConsumer<String, String> receive = (id, name) -> {};

    void register(ServerTracker tracker) {
        legacy.messageBuilder(Identity.class, NetworkDirection.PLAY_TO_CLIENT)
                .encoder((msg, buf) -> { buf.writeUtf(msg.world(), 256); buf.writeUtf(msg.name(), 256); })
                .decoder(buf -> new Identity(buf.readUtf(256), buf.readUtf(256)))
                .consumerMainThread((msg, ctx) -> receive.accept(msg.world(), msg.name())).add();
        current.messageBuilder(Versioned.class, NetworkDirection.PLAY_TO_CLIENT)
                .encoder((msg, buf) -> {
                    buf.writeVarInt(msg.version());
                    buf.writeUtf(msg.world(), 256);
                    buf.writeUtf(msg.name(), 256);
                })
                .decoder(buf -> new Versioned(buf.readVarInt(), buf.readUtf(256), buf.readUtf(256)))
                .consumerMainThread((msg, ctx) -> receive.accept(msg.world(), msg.name())).add();
        query.messageBuilder(Request.class, NetworkDirection.PLAY_TO_SERVER)
                .encoder((msg, buf) -> buf.writeVarInt(msg.version()))
                .decoder(buf -> new Request(buf.readVarInt()))
                .consumerMainThread((msg, ctx) -> {
                    ServerPlayer player = ctx.getSender();
                    if (player != null) tracker.request(player, ServerLifecycleHooks.getCurrentServer(), msg.version());
                }).add();
    }

    public boolean canSend(ServerPlayer player) {
        Connection connection = player.connection.getConnection();
        return current.isRemotePresent(connection) || legacy.isRemotePresent(connection);
    }

    public int send(ServerPlayer player, int version, String world, String display) {
        Connection connection = player.connection.getConnection();
        if (current.isRemotePresent(connection)) {
            current.send(new Versioned(version, world, display), connection);
            return version;
        }
        if (legacy.isRemotePresent(connection)) {
            legacy.send(new Identity(world, display), connection);
            return 0;
        }
        return -1;
    }

    boolean request(Connection connection, int version) {
        if (connection.isMemoryConnection() || !query.isRemotePresent(connection)) return false;
        query.send(new Request(version), connection);
        return true;
    }
}
