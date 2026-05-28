/* -*- c++ -*- */
/*
 * Copyright 2025 gr-hansmod author.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#include "Source_impl.h"
#include <gnuradio/io_signature.h>

namespace gr {
namespace hansmod {

#pragma message("set the following appropriately and remove this warning")
using output_type = float;
Source::sptr Source::make() { return gnuradio::make_block_sptr<Source_impl>(); }


/*
 * The private constructor
 */
Source_impl::Source_impl()
    : gr::sync_block("Source",
                     gr::io_signature::make(0, 0, 0),
                     gr::io_signature::make(
                         1 /* min outputs */, 1 /*max outputs */, sizeof(output_type)))
{
}

/*
 * Our virtual destructor.
 */
Source_impl::~Source_impl() {}

int Source_impl::work(int noutput_items,
                      gr_vector_const_void_star& input_items,
                      gr_vector_void_star& output_items)
{
    auto out = static_cast<output_type*>(output_items[0]);

#pragma message("Implement the signal processing in your block and remove this warning")
    // Do <+signal processing+>

    // Tell runtime system how many output items we produced.
    return noutput_items;
}

} /* namespace hansmod */
} /* namespace gr */
