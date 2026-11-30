/*
 * SPDX-License-Identifier: GPL-2.0-only
 * UDP workloads matching constructor's allreduce/flows with onoff replay.
 */
#ifndef NONMINIMAL_CORRECTNESS_TRAFFIC_H
#define NONMINIMAL_CORRECTNESS_TRAFFIC_H

#include "ns3/applications-module.h"
#include "ns3/internet-module.h"
#include "ns3/network-module.h"

#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>

namespace ns3
{

inline void
InstallNonminimalCorrectnessTraffic(const NodeContainer& hosts,
                                    bool ring,
                                    uint64_t dataSize,
                                    uint32_t numFlows,
                                    uint64_t flowSize,
                                    const std::string& dataRate,
                                    uint32_t packetSize)
{
    const uint32_t n = hosts.GetN();
    NS_ABORT_MSG_IF(n < 2, "Correctness traffic requires at least two hosts");
    NS_ABORT_MSG_IF(packetSize == 0, "packetSize must be greater than zero");
    const uint16_t port = 9;
    // Match constructor: install all sinks before sources, including event order.
    for (uint32_t i = 0; i < n; ++i)
    {
        PacketSinkHelper sink("ns3::UdpSocketFactory",
                              Address(InetSocketAddress(Ipv4Address::GetAny(), port)));
        ApplicationContainer apps = sink.Install(hosts.Get(i));
        apps.Start(Seconds(0.0));
        apps.Stop(Seconds(5.5));
    }
    const uint32_t count = ring ? n : numFlows;
    const uint64_t bytes = ring ? std::max<uint64_t>(1, dataSize / n) * 2 * (n - 1)
                                : flowSize;
    std::cout << "Correctness traffic: mode=" << (ring ? "ring-allreduce" : "udp-flows")
              << " flows=" << count << " bytes_per_flow=" << bytes
              << " packet_size=" << packetSize << " data_rate=" << dataRate
              << " source_start=1 source_stop=5 sink_start=0 sink_stop=5.5" << std::endl;
    for (uint32_t i = 0; i < count; ++i)
    {
        const uint32_t src = i % n;
        const uint32_t offset = ring ? 1 : 1 + ((i / n) % (n - 1));
        const uint32_t dst = (src + offset) % n;
        const Ipv4Address srcIp = hosts.Get(src)->GetObject<Ipv4>()->GetAddress(1, 0).GetLocal();
        const Ipv4Address dstIp = hosts.Get(dst)->GetObject<Ipv4>()->GetAddress(1, 0).GetLocal();
        OnOffHelper onoff("ns3::UdpSocketFactory", InetSocketAddress(dstIp, port));
        onoff.SetConstantRate(DataRate(dataRate));
        onoff.SetAttribute("PacketSize", UintegerValue(packetSize));
        onoff.SetAttribute("MaxBytes", UintegerValue(bytes));
        onoff.SetAttribute("Local", AddressValue(InetSocketAddress(srcIp, 0)));
        ApplicationContainer apps = onoff.Install(hosts.Get(src));
        apps.Start(Seconds(1.0));
        apps.Stop(Seconds(5.0));
    }
}

} // namespace ns3

#endif
