/* -*- c++ -*- */
/*
 * Copyright 2025 Hans Trygve Rørlien.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "SinkSimulated_impl.h"
#include <gnuradio/io_signature.h>
#include <gnuradio/logger.h> 
#include <vector>
#include <pmt/pmt.h>


namespace gr {
namespace hansmod {

void SinkSimulated_impl::handle_message(pmt::pmt_t msg)
{
    const std::vector<uint8_t>& received_vector = pmt::u8vector_elements(msg);

    size_t n_items = received_vector.size();

    bit_check_queue_mutex.lock();
    for (size_t i = 0; i < n_items; ++i) {
        bit_check_queue.push(received_vector[i]);
    }
    bit_check_queue_mutex.unlock();

    std::stringstream firstbits;
    for (size_t i = 0; i < std::min((size_t)10, n_items); ++i) {
        firstbits << (int)received_vector[i] << " ";
    }
    GR_LOG_INFO(d_logger, "RECEIVED: " + std::to_string(n_items) + " bits. Starting with: " + firstbits.str());



}

using input_type = std::complex<float>;
SinkSimulated::sptr SinkSimulated::make()
{
    return gnuradio::make_block_sptr<SinkSimulated_impl>();
}


/*
 * The private constructor
 */
SinkSimulated_impl::SinkSimulated_impl()
    : gr::sync_block("SinkSimulated",
                     gr::io_signature::make(
                         1, 1, sizeof(input_type)),
                     gr::io_signature::make(0, 0, 0))
{
    message_port_register_in(pmt::mp("bit_error_check"));
    set_msg_handler(pmt::mp("bit_error_check"), 
                  std::bind(&SinkSimulated_impl::handle_message, this, std::placeholders::_1));
}

/*
 * Our virtual destructor.
 */
SinkSimulated_impl::~SinkSimulated_impl() {}

int SinkSimulated_impl::work(int noutput_items,
                             gr_vector_const_void_star& input_items,
                             gr_vector_void_star& output_items)
{
    auto in = static_cast<const input_type*>(input_items[0]);

    //Todo:

    //demodulation

    //decoding

    return noutput_items;
}

} /* namespace hansmod */
} /* namespace gr */
