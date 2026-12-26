package tempeststudios.lifetimestattracker;

import net.minecraft.network.Connection;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.simple.SimpleChannel;
import net.minecraftforge.server.ServerLifecycleHooks;

final class EarlyTransport extends ForgeTransport {
    private static SimpleChannel channel(String path) {
        return NetworkRegistry.newSimpleChannel(new ResourceLocation("lifetime_stat_tracker", path), () -> "1",
                NetworkRegistry.acceptMissingOr("1"), NetworkRegistry.acceptMissingOr("1"));
    }

    private final SimpleChannel legacy = channel("world_identity");
    private final SimpleChannel current = channel("world_identity_v2");
    private final SimpleChannel query = channel("world_identity_request");

    void register(ServerTracker tracker) {
        legacy.messageBuilder(Identity.class, 0, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(Identity::write).decoder(Identity::new)
                .consumerMainThread((msg, ctx) -> receive.accept(msg.world(), msg.name())).add();
        current.messageBuilder(Versioned.class, 0, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(Versioned::write).decoder(Versioned::new)
                .consumerMainThread((msg, ctx) -> receive.accept(msg.world(), msg.name())).add();
        query.messageBuilder(Request.class, 0, NetworkDirection.PLAY_TO_SERVER)
                .encoder(Request::write).decoder(Request::new)
                .consumerMainThread((msg, ctx) -> {
                    ServerPlayer player = ctx.get().getSender();
                    if (player != null) tracker.request(player, ServerLifecycleHooks.getCurrentServer(), msg.version());
                }).add();
    }

    // The original public field moved to the common listener in 1.20.2.
    private static Connection connection(ServerPlayer player) {
        try {
            return (Connection) player.connection.getClass().getField("f_9742_").get(player.connection);
        } catch (ReflectiveOperationException failure) {
            throw new IllegalStateException("Cannot read Forge 46/47 connection", failure);
        }
    }

    public boolean canSend(ServerPlayer player) {
        Connection connection = connection(player);
        return current.isRemotePresent(connection) || legacy.isRemotePresent(connection);
    }

    public int send(ServerPlayer player, int version, String world, String display) {
        Connection connection = connection(player);
        if (current.isRemotePresent(connection)) {
            current.sendTo(new Versioned(version, world, display), connection, NetworkDirection.PLAY_TO_CLIENT);
            return version;
        }
        if (legacy.isRemotePresent(connection)) {
            legacy.sendTo(new Identity(world, display), connection, NetworkDirection.PLAY_TO_CLIENT);
            return 0;
        }
        return -1;
    }

    boolean request(Connection connection, int version) {
        if (connection.isMemoryConnection() || !query.isRemotePresent(connection)) return false;
        query.sendToServer(new Request(version));
        return true;
    }
}
