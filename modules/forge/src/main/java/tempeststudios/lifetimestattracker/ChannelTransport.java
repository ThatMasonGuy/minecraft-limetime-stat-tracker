package tempeststudios.lifetimestattracker;

import net.minecraft.network.Connection;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.ChannelBuilder;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.SimpleChannel;
import net.minecraftforge.server.ServerLifecycleHooks;

final class ChannelTransport extends ForgeTransport {
    private static SimpleChannel channel(String path) {
        return ChannelBuilder.named("lifetime_stat_tracker:" + path).networkProtocolVersion(1).optional().simpleChannel();
    }

    private final SimpleChannel legacy = channel("world_identity");
    private final SimpleChannel current = channel("world_identity_v2");
    private final SimpleChannel query = channel("world_identity_request");

    void register(ServerTracker tracker) {
        legacy.messageBuilder(Identity.class, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(Identity::write).decoder(Identity::new)
                .consumerMainThread((msg, ctx) -> receive.accept(msg.world(), msg.name())).add();
        current.messageBuilder(Versioned.class, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(Versioned::write).decoder(Versioned::new)
                .consumerMainThread((msg, ctx) -> receive.accept(msg.world(), msg.name())).add();
        query.messageBuilder(Request.class, NetworkDirection.PLAY_TO_SERVER)
                .encoder(Request::write).decoder(Request::new)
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
