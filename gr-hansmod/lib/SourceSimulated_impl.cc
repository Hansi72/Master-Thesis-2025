/* -*- c++ -*- */
/*
 * Copyright 2025 gr-hansmod author.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "SourceSimulated_impl.h"
#include <gnuradio/io_signature.h>
#include <random>
#include <gnuradio/logger.h>
#include <pmt/pmt.h>
#include <vector>

namespace gr {
namespace hansmod {

using output_type = std::complex<float>;
SourceSimulated::sptr SourceSimulated::make()
{
    return gnuradio::make_block_sptr<SourceSimulated_impl>();
}


/*
 * The private constructor
 */
SourceSimulated_impl::SourceSimulated_impl()
    : gr::sync_block("SourceSimulated",
                     gr::io_signature::make(0, 0, 0),
                     gr::io_signature::make(
                         1 /* min outputs */, 1 /*max outputs */, sizeof(output_type))),
                     d_rng(std::random_device{}())
{
    message_port_register_out(pmt::mp("bit_error_check"));
}

/*
 * Our virtual destructor.
 */
SourceSimulated_impl::~SourceSimulated_impl() {}

int SourceSimulated_impl::work(int noutput_items,
                               gr_vector_const_void_star& input_items,
                               gr_vector_void_star& output_items)
{
    auto out = static_cast<output_type*>(output_items[0]);

    std::uniform_int_distribution<uint8_t> distribution(0, 1);
    std::vector<uint8_t> generated_bits(noutput_items);
    
    //Generate random bits
    for (int i = 0; i < noutput_items; i++) {
        generated_bits[i] = distribution(d_rng);
    }

    //send the data to the message port for error checking at the receiver.
    pmt::pmt_t message = pmt::init_u8vector(noutput_items, generated_bits.data());
    message_port_pub(pmt::mp("bit_error_check"), message);
    std::stringstream firstbits;
    for (size_t i = 0; i < std::min(10, noutput_items); ++i) {
        firstbits << (int)generated_bits[i] << " ";
    }
    GR_LOG_INFO(d_logger, "Sending " + std::to_string(noutput_items) + " bits. First 10 bits: " + firstbits.str());



    //Todo:

    //Modulation and encoding

    

    return noutput_items;
}

} /* namespace hansmod */
} /* namespace gr */
