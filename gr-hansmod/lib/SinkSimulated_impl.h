/* -*- c++ -*- */
/*
 * Copyright 2025 Hans Trygve Rørlien.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_SINKSIMULATED_IMPL_H
#define INCLUDED_HANSMOD_SINKSIMULATED_IMPL_H

#include <gnuradio/hansmod/SinkSimulated.h>
#include <queue>


namespace gr {
namespace hansmod {

class SinkSimulated_impl : public SinkSimulated
{
private:
    void handle_message(pmt::pmt_t msg);
    std::queue<uint8_t> bit_check_queue;
    std::mutex bit_check_queue_mutex;

public:
    SinkSimulated_impl();
    ~SinkSimulated_impl();

    int work(int noutput_items,
             gr_vector_const_void_star& input_items,
             gr_vector_void_star& output_items);
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_SINKSIMULATED_IMPL_H */
