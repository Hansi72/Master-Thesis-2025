/* -*- c++ -*- */
/*
 * Copyright 2025 gr-hansmod author.
 *
 * SPDX-License-Identifier: GPL-3.0-or-later
 */

#ifndef INCLUDED_HANSMOD_SOURCE_IMPL_H
#define INCLUDED_HANSMOD_SOURCE_IMPL_H

#include <gnuradio/hansmod/Source.h>

namespace gr {
namespace hansmod {

class Source_impl : public Source
{
private:
    // Nothing to declare in this block.

public:
    Source_impl();
    ~Source_impl();

    // Where all the action really happens
    int work(int noutput_items,
             gr_vector_const_void_star& input_items,
             gr_vector_void_star& output_items);
};

} // namespace hansmod
} // namespace gr

#endif /* INCLUDED_HANSMOD_SOURCE_IMPL_H */
