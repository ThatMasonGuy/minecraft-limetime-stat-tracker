package tempeststudios.lifetimestattracker;

import java.util.Optional;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.common.ClientCommonPacketListener;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.NetworkRegistry;
import net.neoforged.neoforge.network.PlayNetworkDirection;
import net.neoforged.neoforge.network.simple.SimpleChannel;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

// NeoForge 20.2 and 20.3 only. Neither side requires the channel.
final class SimpleNetwork extends LegacyNetwork {
    private final SimpleChannel channel = NetworkRegistry.ChannelBuilder.named(ID)
            .networkProtocolVersion(() -> "1")
            .clientAcceptedVersions(version -> true)
            .serverAcceptedVersions(version -> true)
            .simpleChannel();

    void register(ServerTracker tracker) {
        channel.registerMessage(0, Identity.class, Identity::write, Identity::new, (msg, ctx) -> {
            ctx.enqueueWork(() -> receive.accept(msg.world(), msg.display()));
            ctx.setPacketHandled(true);
        }, Optional.of(PlayNetworkDirection.PLAY_TO_CLIENT));
        channel.registerMessage(1, Query.class, Query::write, Query::new, (msg, ctx) -> {
            ServerPlayer sender = ctx.getSender();
            if (sender != null) tracker.request(sender, ServerLifecycleHooks.getCurrentServer(), msg.version());
            ctx.setPacketHandled(true);
        }, Optional.of(PlayNetworkDirection.PLAY_TO_SERVER));
    }

    public boolean canSend(ServerPlayer player) {
        return channel.isRemotePresent(player.connection.connection);
    }

    public int send(ServerPlayer player, int version, String world, String display) {
        if (!canSend(player)) return -1;
        channel.sendTo(new Identity(version, world, display), player.connection.connection,
                PlayNetworkDirection.PLAY_TO_CLIENT);
        return version;
    }

    boolean request(ClientCommonPacketListener listener, Connection connection, int version) {
        if (!channel.isRemotePresent(connection)) return false;
        channel.sendToServer(new Query(version));
        return true;
    }
}
