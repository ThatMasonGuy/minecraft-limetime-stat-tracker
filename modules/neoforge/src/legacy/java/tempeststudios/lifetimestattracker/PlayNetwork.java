package tempeststudios.lifetimestattracker;

import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.common.ClientCommonPacketListener;
import net.minecraft.network.protocol.common.ClientboundCustomPayloadPacket;
import net.minecraft.network.protocol.common.ServerboundCustomPayloadPacket;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.fml.javafmlmod.FMLJavaModLoadingContext;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlerEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import net.neoforged.neoforge.server.ServerLifecycleHooks;

// The 20.4 registrar predates StreamCodec.
final class PlayNetwork extends LegacyNetwork {
    void register(ServerTracker tracker) {
        FMLJavaModLoadingContext.get().getModEventBus().addListener(RegisterPayloadHandlerEvent.class, event -> {
            var registry = event.registrar("lifetime_stat_tracker").versioned("1").optional();
            registry.play(ID, Identity::new, (msg, ctx) -> {
                if (ctx.flow() == PacketFlow.CLIENTBOUND) {
                    ctx.workHandler().execute(() -> receive.accept(msg.world(), msg.display()));
                }
            });
            registry.play(QUERY, Query::new, (msg, ctx) -> {
                if (ctx.flow() == PacketFlow.SERVERBOUND && ctx.player().orElse(null) instanceof ServerPlayer sender) {
                    tracker.request(sender, ServerLifecycleHooks.getCurrentServer(), msg.version());
                }
            });
        });
    }

    public boolean canSend(ServerPlayer player) {
        return NetworkRegistry.getInstance().isConnected(player.connection, ID);
    }

    public int send(ServerPlayer player, int version, String world, String display) {
        if (!canSend(player)) return -1;
        player.connection.send(new ClientboundCustomPayloadPacket(new Identity(version, world, display)));
        return version;
    }

    boolean request(ClientCommonPacketListener listener, Connection connection, int version) {
        if (!NetworkRegistry.getInstance().isConnected(listener, QUERY)) return false;
        connection.send(new ServerboundCustomPayloadPacket(new Query(version)));
        return true;
    }
}
